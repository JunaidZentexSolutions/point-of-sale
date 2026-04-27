from sqlalchemy.orm import Session
from models.sales_return_payment import SalesReturnPayment
from schemas.sales_return_payment import SalesReturnPaymentCreate, SalesReturnPaymentUpdate

def create_sales_return_payment(db: Session, data: SalesReturnPaymentCreate):
    payment = SalesReturnPayment(**data.dict())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

def get_all_sales_return_payments(db: Session):
    return db.query(SalesReturnPayment).all()

def get_sales_return_payment(db: Session, payment_id: int):
    return db.query(SalesReturnPayment).filter(SalesReturnPayment.id == payment_id).first()

def update_sales_return_payment(db: Session, payment_id: int, data: SalesReturnPaymentUpdate):
    payment = db.query(SalesReturnPayment).filter(SalesReturnPayment.id == payment_id).first()
    if not payment:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(payment, key, value)
    db.commit()
    db.refresh(payment)
    return payment

def delete_sales_return_payment(db: Session, payment_id: int):
    payment = db.query(SalesReturnPayment).filter(SalesReturnPayment.id == payment_id).first()
    if not payment:
        return None
    db.delete(payment)
    db.commit()
    return payment
