from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal
from models.sales_order_item import SalesOrderItem
from models.product import Product
from models.sales_order import SalesOrder
from schemas.sales_order_item import SalesOrderItemCreate, SalesOrderItemUpdate
from services.customer_price_history_service import update_price_history_after_sale
import logging

logger = logging.getLogger(__name__)

def get_all_sales_order_items(db: Session):
    """Get all sales order items"""
    try:
        return db.query(SalesOrderItem).all()
    except SQLAlchemyError as e:
        logger.error(f"Database error in get_all_sales_order_items: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")

def get_sales_order_item(db: Session, item_id: int):
    """Get a specific sales order item by ID"""
    try:
        return db.query(SalesOrderItem).filter(SalesOrderItem.id == item_id).first()
    except SQLAlchemyError as e:
        logger.error(f"Database error in get_sales_order_item: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")

def create_sales_order_item(db: Session, data: SalesOrderItemCreate):
    """
    Create a new sales order item with proper validation
    """
    try:
        # Validate input
        if data.quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        if data.unit_price <= 0:
            raise ValueError("Unit price must be greater than 0")
        
        # Verify total price matches quantity * unit_price
        calculated_total = data.quantity * data.unit_price
        if abs(float(data.total_price) - float(calculated_total)) > 0.01:  # Allow small rounding differences
            raise ValueError(f"Total price mismatch. Expected {calculated_total}, got {data.total_price}")
        
        # Check product exists
        product = db.query(Product).filter(Product.id == data.product_id).first()
        if not product:
            raise ValueError(f"Product with ID {data.product_id} not found")
        
        # Check sales order exists and get customer info
        sales_order = db.query(SalesOrder).filter(
            SalesOrder.id == data.sales_order_id
        ).first()
        if not sales_order:
            raise ValueError(f"Sales order with ID {data.sales_order_id} not found")
        
        # Check stock availability
        if product.stock_quantity < data.quantity:
            raise ValueError(
                f"Insufficient stock. Available: {product.stock_quantity}, "
                f"Requested: {data.quantity}"
            )
        
        # Check for existing item in the same order
        existing_item = db.query(SalesOrderItem).filter(
            SalesOrderItem.sales_order_id == data.sales_order_id,
            SalesOrderItem.product_id == data.product_id
        ).first()
        
        if existing_item:
            # Update existing item quantity
            new_quantity = existing_item.quantity + data.quantity
            
            # Re-check stock for increased quantity
            if product.stock_quantity < data.quantity:
                raise ValueError(
                    f"Insufficient stock for additional quantity. "
                    f"Available: {product.stock_quantity}, Additional: {data.quantity}"
                )
            
            # Update stock
            product.stock_quantity -= data.quantity
            
            # Update existing item
            existing_item.quantity = new_quantity
            existing_item.unit_price = data.unit_price
            existing_item.total_price = existing_item.quantity * existing_item.unit_price
            
            item = existing_item
        else:
            # Create new item
            item = SalesOrderItem(**data.dict())
            db.add(item)
            
            # Update stock
            product.stock_quantity -= data.quantity
        
        # Update price history if customer exists (not walk-in)
        if sales_order.customer_id:
            update_price_history_after_sale(
                db=db,
                sales_order_id=data.sales_order_id,
                customer_id=sales_order.customer_id,
                product_id=data.product_id,
                unit_price=float(data.unit_price),
                quantity=float(data.quantity),
                total_price=float(data.total_price),
                unit_id=data.unit_id,
                invoice_number=getattr(sales_order, 'invoice_number', None)
            )
        
        db.commit()
        db.refresh(item)
        return item
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error in create_sales_order_item: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error in create_sales_order_item: {str(e)}")
        raise

def update_sales_order_item(db: Session, item_id: int, data: SalesOrderItemUpdate):
    """
    Update sales order item with proper product change handling
    """
    try:
        item = db.query(SalesOrderItem).filter(SalesOrderItem.id == item_id).first()
        if not item:
            return None
        
        # Get update data
        update_data = data.dict(exclude_unset=True)
        
        # Validate if quantity is being updated
        if 'quantity' in update_data and update_data['quantity'] <= 0:
            raise ValueError("Quantity must be greater than 0")
        
        if 'unit_price' in update_data and update_data['unit_price'] <= 0:
            raise ValueError("Unit price must be greater than 0")
        
        # Get sales order for customer info
        sales_order = db.query(SalesOrder).filter(
            SalesOrder.id == item.sales_order_id
        ).first()
        
        # Store old values
        old_quantity = item.quantity
        old_product_id = item.product_id
        old_unit_price = item.unit_price
        
        # Determine new values
        new_quantity = update_data.get('quantity', old_quantity)
        new_product_id = update_data.get('product_id', old_product_id)
        new_unit_price = update_data.get('unit_price', old_unit_price)
        
        # Calculate new total if not provided
        if 'total_price' not in update_data:
            update_data['total_price'] = new_quantity * new_unit_price
        
        # Handle product change
        if old_product_id != new_product_id:
            # Restock old product
            old_product = db.query(Product).filter(Product.id == old_product_id).first()
            if old_product:
                old_product.stock_quantity += old_quantity
            
            # Check and update new product stock
            new_product = db.query(Product).filter(Product.id == new_product_id).first()
            if not new_product:
                raise ValueError(f"New product with ID {new_product_id} not found")
            
            if new_product.stock_quantity < new_quantity:
                raise ValueError(
                    f"Insufficient stock for new product. "
                    f"Available: {new_product.stock_quantity}, Required: {new_quantity}"
                )
            
            # Update new product stock
            new_product.stock_quantity -= new_quantity
            
            # Price history for new product (treat as new sale)
            if sales_order and sales_order.customer_id:
                update_price_history_after_sale(
                    db=db,
                    sales_order_id=item.sales_order_id,
                    customer_id=sales_order.customer_id,
                    product_id=new_product_id,
                    unit_price=float(new_unit_price),
                    quantity=float(new_quantity),
                    total_price=float(update_data['total_price']),
                    unit_id=update_data.get('unit_id', item.unit_id),
                    invoice_number=getattr(sales_order, 'invoice_number', None)
                )
        
        else:
            # Same product, quantity change
            product = db.query(Product).filter(Product.id == old_product_id).first()
            if not product:
                raise ValueError("Product not found")
            
            quantity_diff = new_quantity - old_quantity
            
            if quantity_diff > 0:
                # Increasing quantity
                if product.stock_quantity < quantity_diff:
                    raise ValueError(
                        f"Insufficient stock. Available: {product.stock_quantity}, "
                        f"Additional needed: {quantity_diff}"
                    )
                product.stock_quantity -= quantity_diff
            elif quantity_diff < 0:
                # Decreasing quantity
                product.stock_quantity += abs(quantity_diff)
            
            # Update price history if customer exists and (quantity or price changed)
            if (sales_order and sales_order.customer_id and 
                (old_quantity != new_quantity or old_unit_price != new_unit_price)):
                
                update_price_history_after_sale(
                    db=db,
                    sales_order_id=item.sales_order_id,
                    customer_id=sales_order.customer_id,
                    product_id=old_product_id,
                    unit_price=float(new_unit_price),
                    quantity=float(new_quantity),
                    total_price=float(update_data['total_price']),
                    unit_id=update_data.get('unit_id', item.unit_id),
                    invoice_number=getattr(sales_order, 'invoice_number', None)
                )
        
        # Update item fields
        for key, value in update_data.items():
            setattr(item, key, value)
        
        db.commit()
        db.refresh(item)
        return item
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error in update_sales_order_item: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error in update_sales_order_item: {str(e)}")
        raise

def delete_sales_order_item(db: Session, item_id: int):
    """
    Delete sales order item and restore stock
    """
    try:
        item = db.query(SalesOrderItem).filter(SalesOrderItem.id == item_id).first()
        if not item:
            return None
        
        # Restock product
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.stock_quantity += item.quantity
        
        # Get sales order info for logging (optional)
        sales_order = db.query(SalesOrder).filter(
            SalesOrder.id == item.sales_order_id
        ).first()
        
        # Note: Price history remains intact for record keeping
        # If you want to delete price history, uncomment below:
        # if sales_order and sales_order.customer_id:
        #     delete_price_history_by_sale(
        #         db, 
        #         item.sales_order_id, 
        #         item.product_id
        #     )
        
        db.delete(item)
        db.commit()
        
        # Log deletion
        logger.info(
            f"Deleted sales order item {item_id}. "
            f"Product {item.product_id} restocked with {item.quantity} units."
        )
        
        return item
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error in delete_sales_order_item: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error in delete_sales_order_item: {str(e)}")
        raise

# 🔥 OPTIONAL: Agar aap chahte hain ki delete ke time bhi price history update ho
def update_price_history_on_sales_order_complete(db: Session, sales_order_id: int):
    """
    Jab complete sales order finalize ho (payment complete, invoice generated),
    tab saare items ke price history update karein
    """
    try:
        sales_order = db.query(SalesOrder).filter(SalesOrder.id == sales_order_id).first()
        if not sales_order or not sales_order.customer_id:
            return {"message": "No customer attached or sales order not found"}
        
        # Get all items in this sales order
        items = db.query(SalesOrderItem).filter(SalesOrderItem.sales_order_id == sales_order_id).all()
        
        for item in items:
            update_price_history_after_sale(
                db=db,
                sales_order_id=sales_order_id,
                customer_id=sales_order.customer_id,
                product_id=item.product_id,
                unit_price=float(item.unit_price),
                quantity=float(item.quantity),
                total_price=float(item.total_price),
                unit_id=item.unit_id,
                invoice_number=sales_order.invoice_number if hasattr(sales_order, 'invoice_number') else None
            )
        
        db.commit()
        return {"message": f"Price history updated for {len(items)} items"}
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error in update_price_history_on_sales_order_complete: {str(e)}")
        raise ValueError(f"Database error: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error in update_price_history_on_sales_order_complete: {str(e)}")
        raise

# ✅ NEW FUNCTION: Update product price when changed in sales order
def update_product_price_from_sales_order(db: Session, product_id: int, new_price: float):
    """
    Update product selling price when changed in sales order
    """
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ValueError(f"Product with ID {product_id} not found")
        
        # Update product price
        product.selling_price = new_price
        
        # Also update other price fields for consistency
        if hasattr(product, 'sale_price'):
            product.sale_price = new_price
        if hasattr(product, 'price'):
            product.price = new_price
        
        db.commit()
        logger.info(f"Updated product {product_id} price to {new_price}")
        return product
        
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error updating product price: {str(e)}")
        raise ValueError(f"Failed to update product price: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating product price: {str(e)}")
        raise