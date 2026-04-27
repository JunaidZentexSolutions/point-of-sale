from sqlalchemy.orm import Session
from models.stock_adjustment import StockAdjustment
from schemas.stock_adjustment import StockAdjustmentCreate, StockAdjustmentUpdate

def create_stock_adjustment(db: Session, data: StockAdjustmentCreate):
    adjustment = StockAdjustment(**data.dict())
    db.add(adjustment)
    db.commit()
    db.refresh(adjustment)
    return adjustment

def get_all_stock_adjustments(db: Session):
    return db.query(StockAdjustment).all()

def get_stock_adjustment(db: Session, adjustment_id: int):
    return db.query(StockAdjustment).filter(StockAdjustment.id == adjustment_id).first()

def update_stock_adjustment(db: Session, adjustment_id: int, data: StockAdjustmentUpdate):
    adjustment = db.query(StockAdjustment).filter(StockAdjustment.id == adjustment_id).first()
    if not adjustment:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(adjustment, key, value)
    db.commit()
    db.refresh(adjustment)
    return adjustment

def delete_stock_adjustment(db: Session, adjustment_id: int):
    adjustment = db.query(StockAdjustment).filter(StockAdjustment.id == adjustment_id).first()
    if not adjustment:
        return None
    db.delete(adjustment)
    db.commit()
    return adjustment
