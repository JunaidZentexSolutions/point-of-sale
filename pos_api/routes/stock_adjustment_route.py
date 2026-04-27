from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.stock_adjustment import StockAdjustmentCreate, StockAdjustmentUpdate, StockAdjustmentOut
from services.stock_adjustment_service import (
    create_stock_adjustment,
    get_all_stock_adjustments,
    get_stock_adjustment,
    update_stock_adjustment,
    delete_stock_adjustment
)

router = APIRouter(prefix="/stock-adjustments", tags=["Stock Adjustments"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=StockAdjustmentOut)
def create(data: StockAdjustmentCreate, db: Session = Depends(get_db)):
    return create_stock_adjustment(db, data)

@router.get("/", response_model=list[StockAdjustmentOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_stock_adjustments(db)

@router.get("/{adjustment_id}", response_model=StockAdjustmentOut)
def read_one(adjustment_id: int, db: Session = Depends(get_db)):
    adjustment = get_stock_adjustment(db, adjustment_id)
    if not adjustment:
        raise HTTPException(status_code=404, detail="Stock adjustment not found")
    return adjustment

@router.put("/{adjustment_id}", response_model=StockAdjustmentOut)
def update(adjustment_id: int, data: StockAdjustmentUpdate, db: Session = Depends(get_db)):
    updated = update_stock_adjustment(db, adjustment_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Stock adjustment not found")
    return updated

@router.delete("/{adjustment_id}", response_model=StockAdjustmentOut)
def delete(adjustment_id: int, db: Session = Depends(get_db)):
    deleted = delete_stock_adjustment(db, adjustment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Stock adjustment not found")
    return deleted
