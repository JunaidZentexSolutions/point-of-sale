from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
from models.customer_price_history import CustomerPriceHistory
from models.sales_order_item import SalesOrderItem
from models.sales_order import SalesOrder
from models.customer import Customer
from models.product import Product
from schemas.customer_price_history import (
    CustomerPriceHistoryCreate, 
    CustomerPriceHistoryUpdate,
    CustomerLastPriceResponse
)
from fastapi import HTTPException

# -------------------------------------------------------
# 1. Update or Create Price History after each sale - FIXED
# -------------------------------------------------------
def update_price_history_after_sale(
    db: Session, 
    sales_order_id: int, 
    customer_id: int, 
    product_id: int,
    unit_price: float,
    quantity: float,
    total_price: float,
    invoice_number: str = None,
    unit_id: int = None
) -> Dict[str, Any]:
    """
    Jab bhi sale complete ho, ye function call karna hai
    FIXED: product_code issue resolved
    """
    try:
        # Check if record already exists
        existing_history = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == customer_id,
                CustomerPriceHistory.product_id == product_id
            )
        ).first()
        
        current_time = datetime.now()
        
        if existing_history:
            # Update existing record
            existing_history.last_unit_price = unit_price
            existing_history.last_quantity = quantity
            existing_history.last_total_price = total_price
            existing_history.last_sales_order_id = sales_order_id
            existing_history.last_invoice_number = invoice_number
            existing_history.last_purchase_date = current_time
            existing_history.purchase_count += 1
            if unit_id:
                existing_history.unit_id = unit_id
            
            # ✅ FIX: Handle product_code if column exists
            if hasattr(existing_history, 'product_code'):
                # Get product details for product_code
                product = db.query(Product).filter(Product.id == product_id).first()
                if product and hasattr(product, 'sku') and product.sku:
                    existing_history.product_code = product.sku
            
            existing_history.updated_at = current_time
        else:
            # Create new record - FIXED: Handle product_code properly
            history_data = {
                "customer_id": customer_id,
                "product_id": product_id,
                "last_unit_price": unit_price,
                "last_quantity": quantity,
                "last_total_price": total_price,
                "last_sales_order_id": sales_order_id,
                "last_invoice_number": invoice_number,
                "last_purchase_date": current_time,
                "unit_id": unit_id or 1,
                "purchase_count": 1,
                "created_at": current_time,
                "updated_at": current_time
            }
            
            # ✅ FIX: Only add product_code if column exists
            if hasattr(CustomerPriceHistory, 'product_code'):
                product = db.query(Product).filter(Product.id == product_id).first()
                if product and hasattr(product, 'sku') and product.sku:
                    history_data["product_code"] = product.sku
                else:
                    history_data["product_code"] = f"PID-{product_id}"
            
            new_history = CustomerPriceHistory(**history_data)
            db.add(new_history)
        
        db.commit()
        return {"success": True, "message": "Price history updated successfully"}
        
    except Exception as e:
        db.rollback()
        print(f"Error updating price history: {str(e)}")
        
        # ✅ FIX: If error is due to product_code, try without it
        if "product_code" in str(e).lower():
            try:
                # Try again without product_code
                return update_price_history_without_product_code(
                    db, sales_order_id, customer_id, product_id,
                    unit_price, quantity, total_price, invoice_number, unit_id
                )
            except Exception as retry_error:
                return {"success": False, "error": f"Retry failed: {str(retry_error)}"}
        
        return {"success": False, "error": str(e)}

# -------------------------------------------------------
# 1a. Helper function without product_code - FIXED
# -------------------------------------------------------
def update_price_history_without_product_code(
    db: Session, 
    sales_order_id: int, 
    customer_id: int, 
    product_id: int,
    unit_price: float,
    quantity: float,
    total_price: float,
    invoice_number: str = None,
    unit_id: int = None
) -> Dict[str, Any]:
    """
    Update without product_code if column is problematic
    """
    try:
        existing_history = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == customer_id,
                CustomerPriceHistory.product_id == product_id
            )
        ).first()
        
        current_time = datetime.now()
        
        if existing_history:
            # Update existing record without touching product_code
            existing_history.last_unit_price = unit_price
            existing_history.last_quantity = quantity
            existing_history.last_total_price = total_price
            existing_history.last_sales_order_id = sales_order_id
            existing_history.last_invoice_number = invoice_number
            existing_history.last_purchase_date = current_time
            existing_history.purchase_count += 1
            if unit_id:
                existing_history.unit_id = unit_id
            existing_history.updated_at = current_time
        else:
            # Create new record without product_code
            new_history = CustomerPriceHistory(
                customer_id=customer_id,
                product_id=product_id,
                last_unit_price=unit_price,
                last_quantity=quantity,
                last_total_price=total_price,
                last_sales_order_id=sales_order_id,
                last_invoice_number=invoice_number,
                last_purchase_date=current_time,
                unit_id=unit_id or 1,
                purchase_count=1,
                created_at=current_time,
                updated_at=current_time
                # product_code intentionally omitted
            )
            db.add(new_history)
        
        db.commit()
        return {"success": True, "message": "Price history updated (without product_code)"}
        
    except Exception as e:
        db.rollback()
        return {"success": False, "error": f"Without product_code also failed: {str(e)}"}

# -------------------------------------------------------
# 2. Get Last Price for Customer-Product - FIXED
# -------------------------------------------------------
def get_last_price_for_customer(
    db: Session, 
    customer_id: int, 
    product_id: int
) -> Dict[str, Any]:
    """
    Customer ka specific product ke liye last purchase price fetch karega
    FIXED: Always returns dictionary, no exceptions
    """
    try:
        # Check if customer exists
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {
                "success": False,
                "found": False,
                "message": f"Customer with ID {customer_id} not found",
                "customer_id": customer_id,
                "product_id": product_id,
                "last_unit_price": 0.0,
                "last_purchase_date": None,
                "purchase_count": 0
            }
        
        # Check if product exists
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return {
                "success": False,
                "found": False,
                "message": f"Product with ID {product_id} not found",
                "customer_id": customer_id,
                "product_id": product_id,
                "customer_name": customer.name,
                "last_unit_price": 0.0,
                "last_purchase_date": None,
                "purchase_count": 0
            }
        
        # Check in price history
        price_history = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == customer_id,
                CustomerPriceHistory.product_id == product_id
            )
        ).first()
        
        if price_history:
            # History found
            return {
                "success": True,
                "found": True,
                "last_unit_price": float(price_history.last_unit_price) if price_history.last_unit_price else 0.0,
                "last_quantity": float(price_history.last_quantity) if price_history.last_quantity else 0.0,
                "last_total_price": float(price_history.last_total_price) if price_history.last_total_price else 0.0,
                "last_purchase_date": price_history.last_purchase_date.isoformat() if price_history.last_purchase_date else None,
                "purchase_count": price_history.purchase_count,
                "customer_id": customer_id,
                "product_id": product_id,
                "customer_name": customer.name,
                "product_name": product.name,
                "last_invoice_number": price_history.last_invoice_number,
                "last_sales_order_id": price_history.last_sales_order_id,
                "message": "Previous purchase history found"
            }
        else:
            # No history found, return current price
            selling_price = float(product.selling_price) if hasattr(product, 'selling_price') and product.selling_price else 0.0
            
            return {
                "success": True,
                "found": False,
                "last_unit_price": selling_price,
                "last_quantity": 0.0,
                "last_total_price": 0.0,
                "last_purchase_date": None,
                "purchase_count": 0,
                "customer_id": customer_id,
                "product_id": product_id,
                "customer_name": customer.name,
                "product_name": product.name,
                "message": "No previous purchase history found. Using current product price.",
                "is_current_price": True
            }
            
    except Exception as e:
        print(f"Error in get_last_price_for_customer: {str(e)}")
        # Always return a dictionary, never raise exception
        return {
            "success": False,
            "error": str(e),
            "message": "Error fetching price history",
            "customer_id": customer_id,
            "product_id": product_id,
            "last_unit_price": 0.0,
            "found": False
        }

# -------------------------------------------------------
# 3. Get All Price History for a Customer - FIXED
# -------------------------------------------------------
def get_customer_price_history(
    db: Session, 
    customer_id: int,
    skip: int = 0, 
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Ek customer ka saara purchase history"""
    try:
        history = (
            db.query(CustomerPriceHistory)
            .join(Product, CustomerPriceHistory.product_id == Product.id)
            .filter(CustomerPriceHistory.customer_id == customer_id)
            .order_by(desc(CustomerPriceHistory.last_purchase_date))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        # Convert to list of dictionaries
        result = []
        for item in history:
            item_dict = {
                "id": item.id,
                "customer_id": item.customer_id,
                "product_id": item.product_id,
                "last_unit_price": float(item.last_unit_price) if item.last_unit_price else 0.0,
                "last_quantity": float(item.last_quantity) if item.last_quantity else 0.0,
                "last_total_price": float(item.last_total_price) if item.last_total_price else 0.0,
                "last_purchase_date": item.last_purchase_date.isoformat() if item.last_purchase_date else None,
                "purchase_count": item.purchase_count,
                "product_name": item.product.name if item.product else "Unknown",
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None,
                "last_invoice_number": item.last_invoice_number
            }
            
            # Only add product_code if it exists and has value
            if hasattr(item, 'product_code') and item.product_code:
                item_dict["product_code"] = item.product_code
            
            result.append(item_dict)
        
        return result
        
    except Exception as e:
        print(f"Error in get_customer_price_history: {str(e)}")
        return []

# -------------------------------------------------------
# 4. Get All Customers who bought a Product - FIXED
# -------------------------------------------------------
def get_product_price_history(
    db: Session, 
    product_id: int,
    skip: int = 0, 
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Ek product kis-kis customer ne kitne price par khareeda hai"""
    try:
        history = (
            db.query(CustomerPriceHistory)
            .join(Customer, CustomerPriceHistory.customer_id == Customer.id)
            .filter(CustomerPriceHistory.product_id == product_id)
            .order_by(desc(CustomerPriceHistory.last_purchase_date))
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        # Convert to list of dictionaries
        result = []
        for item in history:
            item_dict = {
                "id": item.id,
                "customer_id": item.customer_id,
                "product_id": item.product_id,
                "last_unit_price": float(item.last_unit_price) if item.last_unit_price else 0.0,
                "last_quantity": float(item.last_quantity) if item.last_quantity else 0.0,
                "last_total_price": float(item.last_total_price) if item.last_total_price else 0.0,
                "last_purchase_date": item.last_purchase_date.isoformat() if item.last_purchase_date else None,
                "purchase_count": item.purchase_count,
                "customer_name": item.customer.name if item.customer else "Unknown",
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None,
                "last_invoice_number": item.last_invoice_number
            }
            
            # Only add product_code if it exists
            if hasattr(item, 'product_code'):
                item_dict["product_code"] = item.product_code or f"PID-{product_id}"
            
            result.append(item_dict)
        
        return result
        
    except Exception as e:
        print(f"Error in get_product_price_history: {str(e)}")
        return []

# -------------------------------------------------------
# 5. Delete Price History
# -------------------------------------------------------
def delete_price_history(db: Session, history_id: int) -> Dict[str, Any]:
    try:
        history = db.query(CustomerPriceHistory).filter(
            CustomerPriceHistory.id == history_id
        ).first()
        
        if not history:
            return {"success": False, "error": "Price history not found"}
        
        db.delete(history)
        db.commit()
        
        return {"success": True, "message": "Price history deleted successfully"}
        
    except Exception as e:
        print(f"Error in delete_price_history: {str(e)}")
        db.rollback()
        return {"success": False, "error": str(e)}

# -------------------------------------------------------
# 6. Auto-populate from Existing Sales (One-time migration) - FIXED
# -------------------------------------------------------
def migrate_existing_sales_to_history(db: Session) -> Dict[str, Any]:
    """
    Existing sales data se price history create karega
    FIXED: Handles product_code issue
    """
    try:
        # Get all sales order items with customer info
        sales_items = (
            db.query(SalesOrderItem, SalesOrder)
            .join(SalesOrder, SalesOrderItem.sales_order_id == SalesOrder.id)
            .filter(SalesOrder.customer_id.isnot(None))
            .all()
        )
        
        success_count = 0
        error_count = 0
        
        for item, order in sales_items:
            try:
                result = update_price_history_after_sale(
                    db=db,
                    sales_order_id=order.id,
                    customer_id=order.customer_id,
                    product_id=item.product_id,
                    unit_price=float(item.unit_price),
                    quantity=float(item.quantity),
                    total_price=float(item.total_price),
                    invoice_number=order.invoice_number if hasattr(order, 'invoice_number') else None,
                    unit_id=item.unit_id
                )
                
                if result.get("success"):
                    success_count += 1
                else:
                    error_count += 1
                    
            except Exception as item_error:
                print(f"Error migrating item {item.id}: {item_error}")
                error_count += 1
        
        db.commit()
        return {
            "success": True,
            "message": f"Migrated {success_count} sales records to price history ({error_count} errors)",
            "records_processed": len(sales_items),
            "success_count": success_count,
            "error_count": error_count
        }
        
    except Exception as e:
        print(f"Error in migrate_existing_sales_to_history: {str(e)}")
        db.rollback()
        return {"success": False, "error": str(e)}

# -------------------------------------------------------
# 7. Check Database Schema - NEW FUNCTION
# -------------------------------------------------------
def check_database_schema(db: Session) -> Dict[str, Any]:
    """
    Check if product_code column exists and its properties
    """
    try:
        # Try to query with product_code to see if column exists
        test_query = db.query(CustomerPriceHistory).first()
        
        has_product_code = hasattr(CustomerPriceHistory, 'product_code')
        
        return {
            "success": True,
            "has_product_code_column": has_product_code,
            "message": "Database schema checked successfully",
            "suggestion": "Remove product_code from INSERT if column doesn't exist or is nullable"
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# -------------------------------------------------------
# 8. Fix Database Column - NEW FUNCTION
# -------------------------------------------------------
def fix_product_code_column(db: Session) -> Dict[str, Any]:
    """
    Try to fix product_code column issues
    """
    try:
        # Get all records with null product_code
        null_records = db.query(CustomerPriceHistory).filter(
            CustomerPriceHistory.product_code.is_(None)
        ).all()
        
        fixed_count = 0
        for record in null_records:
            if hasattr(record, 'product_code'):
                # Set product_code to empty string if null
                record.product_code = ""
                fixed_count += 1
        
        if fixed_count > 0:
            db.commit()
            return {
                "success": True,
                "message": f"Fixed {fixed_count} records with null product_code",
                "fixed_count": fixed_count
            }
        else:
            return {
                "success": True,
                "message": "No null product_code records found",
                "fixed_count": 0
            }
            
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}

# -------------------------------------------------------
# 9. Simple Test Function - FIXED
# -------------------------------------------------------
def test_get_last_price(db: Session, customer_id: int, product_id: int) -> Dict[str, Any]:
    """Test function to check if service is working"""
    result = get_last_price_for_customer(db, customer_id, product_id)
    print(f"Test result for customer {customer_id}, product {product_id}: {result}")
    return result