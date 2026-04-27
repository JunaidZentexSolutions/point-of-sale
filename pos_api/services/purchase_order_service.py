from sqlalchemy.orm import Session
from models.purchase_order import PurchaseOrder
from models.purchase_payment import PurchasePayment  # ✅ import payments model
from schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderUpdate

def create_purchase_order(db: Session, data: PurchaseOrderCreate):
    db_order = PurchaseOrder(**data.dict())
    db.add(db_order)
    try:
        db.commit()
        db.refresh(db_order)
        return db_order
    except Exception as e:
        db.rollback()
        raise e

def get_purchase_orders(db: Session):
    return db.query(PurchaseOrder).all()

def get_purchase_order(db: Session, order_id: int):
    return db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()

def update_purchase_order(db: Session, order_id: int, data: PurchaseOrderUpdate):
    db_order = get_purchase_order(db, order_id)
    if not db_order:
        return None
    
    # Convert data dict and filter out None values
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    
    for key, value in update_data.items():
        setattr(db_order, key, value)
    
    try:
        db.commit()
        db.refresh(db_order)
        return db_order
    except Exception as e:
        db.rollback()
        raise e

def delete_purchase_order(db: Session, order_id: int):
    db_order = get_purchase_order(db, order_id)
    if not db_order:
        return None
    try:
        # ✅ Delete related payments first
        db.query(PurchasePayment).filter(PurchasePayment.purchase_order_id == order_id).delete(synchronize_session=False)

        # ✅ Delete related items handled by cascade
        db.delete(db_order)
        db.commit()
        return db_order
    except Exception as e:
        db.rollback()
        raise e