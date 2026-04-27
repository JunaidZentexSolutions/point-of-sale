from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_payment import SalesPaymentCreate, SalesPaymentUpdate, SalesPaymentOut
from services.sales_payment_service import (
    create_sales_payment,
    get_all_sales_payments,
    get_sales_payment,
    update_sales_payment,
    delete_sales_payment
)

router = APIRouter(prefix="/sales-payments", tags=["Sales Payments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SalesPaymentOut)
def create(data: SalesPaymentCreate, db: Session = Depends(get_db)):
    return create_sales_payment(db, data)

@router.get("/", response_model=list[SalesPaymentOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_sales_payments(db)

@router.get("/{payment_id}", response_model=SalesPaymentOut)
def read_one(payment_id: int, db: Session = Depends(get_db)):
    payment = get_sales_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Sales payment not found")
    return payment

@router.put("/{payment_id}", response_model=SalesPaymentOut)
def update(payment_id: int, data: SalesPaymentUpdate, db: Session = Depends(get_db)):
    updated = update_sales_payment(db, payment_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Sales payment not found")
    return updated

@router.delete("/{payment_id}", response_model=SalesPaymentOut)
def delete(payment_id: int, db: Session = Depends(get_db)):
    deleted = delete_sales_payment(db, payment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Sales payment not found")
    return deleted
