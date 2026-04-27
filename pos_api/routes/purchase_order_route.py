from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import SessionLocal
from schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderUpdate, PurchaseOrderOut
from services.purchase_order_service import (
    create_purchase_order,
    get_purchase_orders,
    get_purchase_order,
    update_purchase_order,
    delete_purchase_order
)

router = APIRouter(prefix="/purchase-orders", tags=["Purchase Orders"])

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 🟢 Create Purchase Order
@router.post("/", response_model=PurchaseOrderOut)
def create(order: PurchaseOrderCreate, db: Session = Depends(get_db)):
    return create_purchase_order(db, order)


# 🟢 Get All Purchase Orders
@router.get("/", response_model=list[PurchaseOrderOut])
def read_all(db: Session = Depends(get_db)):
    return get_purchase_orders(db)


# 🟢 Get Single Purchase Order by ID
@router.get("/{order_id}", response_model=PurchaseOrderOut)
def read_one(order_id: int, db: Session = Depends(get_db)):
    order = get_purchase_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    return order


# 🟢 Update Purchase Order
@router.put("/{order_id}", response_model=PurchaseOrderOut)
def update(order_id: int, data: PurchaseOrderUpdate, db: Session = Depends(get_db)):
    updated = update_purchase_order(db, order_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    return updated


# 🗑️ Delete Purchase Order (and all related items)
@router.delete("/{order_id}", response_model=PurchaseOrderOut)
def delete(order_id: int, db: Session = Depends(get_db)):
    try:
        deleted = delete_purchase_order(db, order_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Purchase order not found")
        return deleted

    except IntegrityError as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete order due to related records. ({str(e.orig)})"
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )
