from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException

from models.purchase_order_item import PurchaseOrderItem
from models.product import Product
from schemas.purchase_order_item import PurchaseOrderItemCreate, PurchaseOrderItemUpdate


# ===================================================
# 🟢 CREATE Purchase Order Item
# ===================================================
def create_purchase_order_item(db: Session, data: PurchaseOrderItemCreate):
    try:
        # 🧩 Create new item
        db_item = PurchaseOrderItem(
            purchase_order_id=data.purchase_order_id,
            product_id=data.product_id,
            unit_id=data.unit_id,
            quantity=data.quantity,
            unit_price=data.unit_price,
            total_price=data.total_price,
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)

        # 🟢 Update Product Stock
        product = db.query(Product).filter(Product.id == data.product_id).first()
        if product:
            product.stock_quantity = (product.stock_quantity or 0) + float(data.quantity)
            db.commit()
            db.refresh(product)

        return db_item

    except SQLAlchemyError as e:
        db.rollback()
        print(f"❌ DB Error in create_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail="Database error while creating purchase order item.")
    except Exception as e:
        db.rollback()
        print(f"⚠️ Unexpected Error in create_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===================================================
# 🟢 READ ALL ITEMS
# ===================================================
def get_all_purchase_order_items(db: Session):
    try:
        return db.query(PurchaseOrderItem).order_by(PurchaseOrderItem.id.desc()).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching purchase order items: {e}")


# ===================================================
# 🟢 READ SINGLE ITEM
# ===================================================
def get_purchase_order_item(db: Session, item_id: int):
    try:
        return db.query(PurchaseOrderItem).filter(PurchaseOrderItem.id == item_id).first()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching purchase order item: {e}")


# ===================================================
# 🟢 READ ITEMS BY ORDER ID
# ===================================================
def get_items_by_order(db: Session, order_id: int):
    try:
        return db.query(PurchaseOrderItem).filter(PurchaseOrderItem.purchase_order_id == order_id).all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching items for order ID {order_id}: {e}")


# ===================================================
# 🟢 UPDATE ITEM + Adjust Product Stock
# ===================================================
def update_purchase_order_item(db: Session, item_id: int, data: PurchaseOrderItemUpdate):
    db_item = get_purchase_order_item(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Purchase order item not found.")

    try:
        old_quantity = float(db_item.quantity)
        new_quantity = float(data.quantity or old_quantity)
        diff = new_quantity - old_quantity

        # ✅ Update fields dynamically
        for key, value in data.dict(exclude_unset=True).items():
            setattr(db_item, key, value)

        db.commit()
        db.refresh(db_item)

        # 🟢 Adjust Product Stock
        product = db.query(Product).filter(Product.id == db_item.product_id).first()
        if product:
            product.stock_quantity = (product.stock_quantity or 0) + diff
            db.commit()
            db.refresh(product)

        return db_item

    except SQLAlchemyError as e:
        db.rollback()
        print(f"❌ DB Error in update_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail="Database error while updating item.")
    except Exception as e:
        db.rollback()
        print(f"⚠️ Unexpected Error in update_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===================================================
# 🗑️ DELETE ITEM + Adjust Product Stock
# ===================================================
def delete_purchase_order_item(db: Session, item_id: int):
    db_item = get_purchase_order_item(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Purchase order item not found.")

    try:
        # 🟢 Adjust Stock Before Deleting
        product = db.query(Product).filter(Product.id == db_item.product_id).first()
        if product:
            current_stock = float(product.stock_quantity or 0)
            quantity_to_deduct = float(db_item.quantity)
            product.stock_quantity = max(0, current_stock - quantity_to_deduct)
            db.commit()
            db.refresh(product)

        db.delete(db_item)
        db.commit()

        return db_item  # ✅ Return deleted item (for consistent response schema)

    except SQLAlchemyError as e:
        db.rollback()
        print(f"❌ DB Error in delete_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail="Database error while deleting item.")
    except Exception as e:
        db.rollback()
        print(f"⚠️ Unexpected Error in delete_purchase_order_item: {e}")
        raise HTTPException(status_code=500, detail=str(e))
