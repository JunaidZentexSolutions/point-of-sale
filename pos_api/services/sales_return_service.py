from sqlalchemy.orm import Session
from models.sales_return import SalesReturn
from schemas.sales_return import SalesReturnCreate, SalesReturnUpdate

def create_sales_return(db: Session, data: SalesReturnCreate):
    return_record = SalesReturn(**data.dict())
    db.add(return_record)
    db.commit()
    db.refresh(return_record)
    return return_record

def get_all_sales_returns(db: Session):
    return db.query(SalesReturn).all()

def get_sales_return(db: Session, return_id: int):
    return db.query(SalesReturn).filter(SalesReturn.id == return_id).first()

def update_sales_return(db: Session, return_id: int, data: SalesReturnUpdate):
    return_record = db.query(SalesReturn).filter(SalesReturn.id == return_id).first()
    if not return_record:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(return_record, key, value)
    db.commit()
    db.refresh(return_record)
    return return_record

def delete_sales_return(db: Session, return_id: int):
    return_record = db.query(SalesReturn).filter(SalesReturn.id == return_id).first()
    if not return_record:
        return None
    db.delete(return_record)
    db.commit()
    return return_record
