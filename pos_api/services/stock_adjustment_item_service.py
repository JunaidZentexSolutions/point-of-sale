from sqlalchemy.orm import Session
from models.stock_adjustment_item import StockAdjustmentItem
from schemas.stock_adjustment_item import StockAdjustmentItemCreate, StockAdjustmentItemUpdate

def create_stock_adjustment_item(db: Session, data: StockAdjustmentItemCreate):
    new_item = StockAdjustmentItem(**data.dict())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

def get_all_stock_adjustment_items(db: Session):
    return db.query(StockAdjustmentItem).all()

def get_stock_adjustment_item(db: Session, item_id: int):
    return db.query(StockAdjustmentItem).filter(StockAdjustmentItem.id == item_id).first()

def update_stock_adjustment_item(db: Session, item_id: int, data: StockAdjustmentItemUpdate):
    item = db.query(StockAdjustmentItem).filter(StockAdjustmentItem.id == item_id).first()
    if item:
        for key, value in data.dict().items():
            setattr(item, key, value)
        db.commit()
        db.refresh(item)
    return item

def delete_stock_adjustment_item(db: Session, item_id: int):
    item = db.query(StockAdjustmentItem).filter(StockAdjustmentItem.id == item_id).first()
    if item:
        db.delete(item)
        db.commit()
    return item
