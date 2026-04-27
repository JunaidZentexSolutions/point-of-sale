from sqlalchemy.orm import Session
from models.sales_payment import SalesPayment
from schemas.sales_payment import SalesPaymentCreate, SalesPaymentUpdate

def create_sales_payment(db: Session, data: SalesPaymentCreate):
    payment = SalesPayment(**data.dict())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

def get_all_sales_payments(db: Session):
    return db.query(SalesPayment).all()

def get_sales_payment(db: Session, payment_id: int):
    return db.query(SalesPayment).filter(SalesPayment.id == payment_id).first()

def update_sales_payment(db: Session, payment_id: int, data: SalesPaymentUpdate):
    payment = db.query(SalesPayment).filter(SalesPayment.id == payment_id).first()
    if not payment:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(payment, key, value)
    db.commit()
    db.refresh(payment)
    return payment

def delete_sales_payment(db: Session, payment_id: int):
    payment = db.query(SalesPayment).filter(SalesPayment.id == payment_id).first()
    if not payment:
        return None
    db.delete(payment)
    db.commit()
    return payment
