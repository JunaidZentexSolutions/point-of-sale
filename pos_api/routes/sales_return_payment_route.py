from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_return_payment import (
    SalesReturnPaymentCreate,
    SalesReturnPaymentUpdate,
    SalesReturnPaymentOut,
)
from services.sales_return_payment_service import (
    create_sales_return_payment,
    get_all_sales_return_payments,
    get_sales_return_payment,
    update_sales_return_payment,
    delete_sales_return_payment
)

router = APIRouter(prefix="/sales-return-payments", tags=["Sales Return Payments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SalesReturnPaymentOut)
def create(data: SalesReturnPaymentCreate, db: Session = Depends(get_db)):
    return create_sales_return_payment(db, data)

@router.get("/", response_model=list[SalesReturnPaymentOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_sales_return_payments(db)

@router.get("/{payment_id}", response_model=SalesReturnPaymentOut)
def read_one(payment_id: int, db: Session = Depends(get_db)):
    payment = get_sales_return_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Sales return payment not found")
    return payment

@router.put("/{payment_id}", response_model=SalesReturnPaymentOut)
def update(payment_id: int, data: SalesReturnPaymentUpdate, db: Session = Depends(get_db)):
    updated = update_sales_return_payment(db, payment_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Sales return payment not found")
    return updated

@router.delete("/{payment_id}", response_model=SalesReturnPaymentOut)
def delete(payment_id: int, db: Session = Depends(get_db)):
    deleted = delete_sales_return_payment(db, payment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Sales return payment not found")
    return deleted
