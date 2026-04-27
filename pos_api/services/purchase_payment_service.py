from sqlalchemy.orm import Session
from models.purchase_payment import PurchasePayment
from models.purchase_order import PurchaseOrder  # ✅ IMPORT ADDED
from schemas.purchase_payment import PurchasePaymentCreate, PurchasePaymentUpdate

def create_payment(db: Session, data: PurchasePaymentCreate):
    # ✅ First, check if purchase order exists
    purchase_order = db.query(PurchaseOrder).filter(
        PurchaseOrder.id == data.purchase_order_id
    ).first()
    
    if not purchase_order:
        raise ValueError(f"Purchase order with ID {data.purchase_order_id} not found")
    
    # ✅ Create payment record
    db_payment = PurchasePayment(**data.dict())
    db.add(db_payment)
    
    try:
        # ✅ Calculate total paid amount from all payments
        all_payments = db.query(PurchasePayment).filter(
            PurchasePayment.purchase_order_id == data.purchase_order_id
        ).all()
        
        total_paid = sum(p.amount_paid for p in all_payments) if all_payments else 0
        
        # ✅ You can either:
        # Option 1: Add paid_amount and balance fields to PurchaseOrder model
        # Option 2: Calculate balance on the fly
        
        # For now, just save the payment
        db.commit()
        db.refresh(db_payment)
        
        print(f"✅ Payment created: {db_payment.id}")
        print(f"✅ Order {purchase_order.id}: Total={purchase_order.total_amount}, Paid={total_paid}")
        
        return db_payment
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating payment: {str(e)}")
        raise e

def get_payments(db: Session):
    return db.query(PurchasePayment).all()

def get_payment(db: Session, payment_id: int):
    return db.query(PurchasePayment).filter(PurchasePayment.id == payment_id).first()

def get_payments_by_order(db: Session, order_id: int):
    return db.query(PurchasePayment).filter(PurchasePayment.purchase_order_id == order_id).all()

def update_payment(db: Session, payment_id: int, data: PurchasePaymentUpdate):
    db_payment = get_payment(db, payment_id)
    if not db_payment:
        return None
    
    # ✅ Get the purchase order
    purchase_order = db.query(PurchaseOrder).filter(
        PurchaseOrder.id == db_payment.purchase_order_id
    ).first()
    
    if not purchase_order:
        raise ValueError(f"Purchase order with ID {db_payment.purchase_order_id} not found")
    
    # ✅ Store old amount for adjustment
    old_amount = db_payment.amount_paid
    
    # Convert data dict and filter out None values
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    
    # ✅ If amount_paid is being updated, adjust payment record
    if 'amount_paid' in update_data:
        new_amount = update_data['amount_paid']
        db_payment.amount_paid = new_amount
    
    # Update other payment fields
    for key, value in update_data.items():
        if key != 'amount_paid':  # Already handled above
            setattr(db_payment, key, value)
    
    try:
        db.commit()
        db.refresh(db_payment)
        print(f"✅ Payment updated: {db_payment.id}")
        return db_payment
    except Exception as e:
        db.rollback()
        raise e

def delete_payment(db: Session, payment_id: int):
    db_payment = get_payment(db, payment_id)
    if not db_payment:
        return None
    
    try:
        # Delete the payment
        db.delete(db_payment)
        db.commit()
        
        print(f"✅ Payment deleted: {payment_id}")
        return db_payment
        
    except Exception as e:
        db.rollback()
        raise e

# ✅ NEW FUNCTION: Calculate order summary
def get_order_summary(db: Session, order_id: int):
    """Get payment summary for a purchase order"""
    purchase_order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not purchase_order:
        return None
    
    payments = get_payments_by_order(db, order_id)
    total_paid = sum(p.amount_paid for p in payments) if payments else 0
    balance = purchase_order.total_amount - total_paid
    
    return {
        "order_id": order_id,
        "total_amount": purchase_order.total_amount,
        "paid_amount": total_paid,
        "balance": balance,
        "payment_count": len(payments) if payments else 0,
        "payments": payments
    }+6