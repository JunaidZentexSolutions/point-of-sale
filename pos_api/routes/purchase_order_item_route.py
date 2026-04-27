from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from sqlalchemy.orm import Session
from typing import List, Optional

from database import SessionLocal
from schemas.purchase_order_item import (
    PurchaseOrderItemCreate,
    PurchaseOrderItemUpdate,
    PurchaseOrderItemOut,
)
from services.purchase_order_item_service import (
    create_purchase_order_item,
    get_all_purchase_order_items,
    get_purchase_order_item,
    get_items_by_order,
    update_purchase_order_item,
    delete_purchase_order_item,
)

# ✅ Router Setup
router = APIRouter(prefix="/purchase-order-items", tags=["Purchase Order Items"])


# ------------------------------------------------------
# 🧩 Database Dependency
# ------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ======================================================
# 🟢 Create Purchase Order Item
# ======================================================
@router.post("/", response_model=PurchaseOrderItemOut)
def create_item(item_data: PurchaseOrderItemCreate = Body(...), db: Session = Depends(get_db)):
    """Create a new purchase order item and update product stock."""
    if not item_data.purchase_order_id or not item_data.product_id:
        raise HTTPException(status_code=422, detail="purchase_order_id and product_id are required")

    try:
        new_item = create_purchase_order_item(db, item_data)
        return new_item
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating item: {str(e)}")


# ======================================================
# 🟢 Get All Purchase Order Items (Optional filter by Order ID)
# ======================================================
@router.get("/", response_model=List[PurchaseOrderItemOut])
def list_items(
    purchase_order_id: Optional[int] = Query(None, description="Filter items by purchase_order_id"),
    db: Session = Depends(get_db),
):
    """Fetch all purchase order items, or filter by order_id."""
    try:
        if purchase_order_id:
            return get_items_by_order(db, purchase_order_id)
        return get_all_purchase_order_items(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching purchase order items: {str(e)}")


# ======================================================
# 🟢 Get Items by Purchase Order ID (for `/purchase-order-items/order/{order_id}`)
# ======================================================
@router.get("/order/{order_id}", response_model=List[PurchaseOrderItemOut])
def list_items_by_order(
    order_id: int = Path(..., gt=0, description="Purchase Order ID"),
    db: Session = Depends(get_db),
):
    """Fetch all items belonging to a specific purchase order."""
    try:
        items = get_items_by_order(db, order_id)
        if not items:
            raise HTTPException(status_code=404, detail="No items found for this purchase order")
        return items
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching items by order: {str(e)}")


# ======================================================
# 🟢 Get Single Purchase Order Item by ID
# ======================================================
@router.get("/{item_id}", response_model=PurchaseOrderItemOut)
def get_item(
    item_id: int = Path(..., gt=0, description="Purchase Order Item ID"),
    db: Session = Depends(get_db),
):
    """Get a single purchase order item by ID."""
    item = get_purchase_order_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Purchase order item not found")
    return item


# ======================================================
# 🟢 Update Purchase Order Item
# ======================================================
@router.put("/{item_id}", response_model=PurchaseOrderItemOut)
def update_item(
    item_id: int = Path(..., gt=0, description="Purchase Order Item ID"),
    data: PurchaseOrderItemUpdate = Body(...),
    db: Session = Depends(get_db),
):
    """Update a purchase order item and adjust product stock automatically."""
    try:
        updated = update_purchase_order_item(db, item_id, data)
        if not updated:
            raise HTTPException(status_code=404, detail="Purchase order item not found for update")
        return updated
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating item: {str(e)}")


# ======================================================
# 🗑️ Delete Purchase Order Item
# ======================================================
@router.delete("/{item_id}", response_model=PurchaseOrderItemOut)
def delete_item(
    item_id: int = Path(..., gt=0, description="Purchase Order Item ID"),
    db: Session = Depends(get_db),
):
    """Delete a purchase order item and automatically decrease stock."""
    try:
        deleted = delete_purchase_order_item(db, item_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Purchase order item not found for deletion")
        return deleted
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting item: {str(e)}")
