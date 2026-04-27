from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_return_item import SalesReturnItemCreate, SalesReturnItemUpdate, SalesReturnItemOut
from services.sales_return_item_service import (
    create_sales_return_item,
    get_all_sales_return_items,
    get_sales_return_item,
    update_sales_return_item,
    delete_sales_return_item
)

router = APIRouter(prefix="/sales-return-items", tags=["Sales Return Items"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SalesReturnItemOut)
def create(data: SalesReturnItemCreate, db: Session = Depends(get_db)):
    return create_sales_return_item(db, data)

@router.get("/", response_model=list[SalesReturnItemOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_sales_return_items(db)

@router.get("/{item_id}", response_model=SalesReturnItemOut)
def read_one(item_id: int, db: Session = Depends(get_db)):
    item = get_sales_return_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.put("/{item_id}", response_model=SalesReturnItemOut)
def update(item_id: int, data: SalesReturnItemUpdate, db: Session = Depends(get_db)):
    item = update_sales_return_item(db, item_id, data)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.delete("/{item_id}", response_model=SalesReturnItemOut)
def delete(item_id: int, db: Session = Depends(get_db)):
    item = delete_sales_return_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
