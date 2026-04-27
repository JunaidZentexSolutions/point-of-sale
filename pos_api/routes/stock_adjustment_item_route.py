from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.stock_adjustment_item import (
    StockAdjustmentItemCreate, StockAdjustmentItemUpdate, StockAdjustmentItemOut
)
from services.stock_adjustment_item_service import (
    create_stock_adjustment_item,
    get_all_stock_adjustment_items,
    get_stock_adjustment_item,
    update_stock_adjustment_item,
    delete_stock_adjustment_item
)

router = APIRouter(prefix="/stock-adjustment-items", tags=["Stock Adjustment Items"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=StockAdjustmentItemOut)
def create(data: StockAdjustmentItemCreate, db: Session = Depends(get_db)):
    return create_stock_adjustment_item(db, data)

@router.get("/", response_model=list[StockAdjustmentItemOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_stock_adjustment_items(db)

@router.get("/{item_id}", response_model=StockAdjustmentItemOut)
def read_one(item_id: int, db: Session = Depends(get_db)):
    item = get_stock_adjustment_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.put("/{item_id}", response_model=StockAdjustmentItemOut)
def update(item_id: int, data: StockAdjustmentItemUpdate, db: Session = Depends(get_db)):
    item = update_stock_adjustment_item(db, item_id, data)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.delete("/{item_id}", response_model=StockAdjustmentItemOut)
def delete(item_id: int, db: Session = Depends(get_db)):
    item = delete_stock_adjustment_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
