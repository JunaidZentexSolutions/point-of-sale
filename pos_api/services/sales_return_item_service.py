from sqlalchemy.orm import Session
from models.sales_return_item import SalesReturnItem
from schemas.sales_return_item import SalesReturnItemCreate, SalesReturnItemUpdate

def create_sales_return_item(db: Session, data: SalesReturnItemCreate):
    item = SalesReturnItem(**data.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def get_all_sales_return_items(db: Session):
    return db.query(SalesReturnItem).all()

def get_sales_return_item(db: Session, item_id: int):
    return db.query(SalesReturnItem).filter(SalesReturnItem.id == item_id).first()

def update_sales_return_item(db: Session, item_id: int, data: SalesReturnItemUpdate):
    item = db.query(SalesReturnItem).filter(SalesReturnItem.id == item_id).first()
    if not item:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

def delete_sales_return_item(db: Session, item_id: int):
    item = db.query(SalesReturnItem).filter(SalesReturnItem.id == item_id).first()
    if not item:
        return None
    db.delete(item)
    db.commit()
    return item
