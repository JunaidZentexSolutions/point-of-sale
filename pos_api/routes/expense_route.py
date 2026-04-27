from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseOut
from services.expense_service import (
    create_expense,
    get_expenses,
    get_expense,
    update_expense,
    delete_expense
)

router = APIRouter(prefix="/expenses", tags=["Expenses"])
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=ExpenseOut)
def create(expense: ExpenseCreate, db: Session = Depends(get_db)):
    return create_expense(db, expense)

@router.get("/", response_model=list[ExpenseOut])
def read_all(db: Session = Depends(get_db)):
    return get_expenses(db)

@router.get("/{expense_id}", response_model=ExpenseOut)
def read_one(expense_id: int, db: Session = Depends(get_db)):
    expense = get_expense(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense

@router.put("/{expense_id}", response_model=ExpenseOut)
def update(expense_id: int, update_data: ExpenseUpdate, db: Session = Depends(get_db)):
    updated = update_expense(db, expense_id, update_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Expense not found")
    return updated

@router.delete("/{expense_id}", response_model=ExpenseOut)
def delete(expense_id: int, db: Session = Depends(get_db)):
    deleted = delete_expense(db, expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")
    return deleted
