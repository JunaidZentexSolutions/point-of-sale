from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.purchase_payment import PurchasePaymentCreate, PurchasePaymentUpdate, PurchasePaymentOut
from services.purchase_payment_service import (
    create_payment,
    get_payments,
    get_payment,
    get_payments_by_order,
    update_payment,
    delete_payment
)

router = APIRouter(prefix="/purchase-payments", tags=["Purchase Payments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=PurchasePaymentOut)
def create(payment: PurchasePaymentCreate, db: Session = Depends(get_db)):
    return create_payment(db, payment)

@router.get("/", response_model=list[PurchasePaymentOut])
def read_all(db: Session = Depends(get_db)):
    return get_payments(db)

@router.get("/order/{order_id}", response_model=list[PurchasePaymentOut])
def read_by_order(order_id: int, db: Session = Depends(get_db)):
    return get_payments_by_order(db, order_id)

@router.get("/{payment_id}", response_model=PurchasePaymentOut)
def read_one(payment_id: int, db: Session = Depends(get_db)):
    payment = get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@router.put("/{payment_id}", response_model=PurchasePaymentOut)
def update(payment_id: int, data: PurchasePaymentUpdate, db: Session = Depends(get_db)):
    updated = update_payment(db, payment_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Payment not found")
    return updated

@router.delete("/{payment_id}", response_model=PurchasePaymentOut)
def delete(payment_id: int, db: Session = Depends(get_db)):
    deleted = delete_payment(db, payment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Payment not found")
    return deleted
