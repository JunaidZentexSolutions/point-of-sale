from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_return import SalesReturnCreate, SalesReturnUpdate, SalesReturnOut
from services.sales_return_service import (
    create_sales_return,
    get_all_sales_returns,
    get_sales_return,
    update_sales_return,
    delete_sales_return
)

router = APIRouter(prefix="/sales-returns", tags=["Sales Returns"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SalesReturnOut)
def create(data: SalesReturnCreate, db: Session = Depends(get_db)):
    return create_sales_return(db, data)

@router.get("/", response_model=list[SalesReturnOut])
def read_all(db: Session = Depends(get_db)):
    return get_all_sales_returns(db)

@router.get("/{return_id}", response_model=SalesReturnOut)
def read_one(return_id: int, db: Session = Depends(get_db)):
    record = get_sales_return(db, return_id)
    if not record:
        raise HTTPException(status_code=404, detail="Sales return not found")
    return record

@router.put("/{return_id}", response_model=SalesReturnOut)
def update(return_id: int, data: SalesReturnUpdate, db: Session = Depends(get_db)):
    updated = update_sales_return(db, return_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Sales return not found")
    return updated

@router.delete("/{return_id}", response_model=SalesReturnOut)
def delete(return_id: int, db: Session = Depends(get_db)):
    deleted = delete_sales_return(db, return_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Sales return not found")
    return deleted
