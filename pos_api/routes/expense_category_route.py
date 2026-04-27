from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.expense_category import (
    ExpenseCategoryCreate, ExpenseCategoryUpdate, ExpenseCategoryOut
)
from services.expense_category_service import (
    create_expense_category,
    get_expense_categories,
    get_expense_category,
    update_expense_category,
    delete_expense_category
)




# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from database import SessionLocal
# from schemas.product import ProductCreate, ProductUpdate, Product
# from typing import List
# from services.product_service import (
#     create_product,
#     list_products,
#     get_product,
#     update_product,
#     delete_product,
# )



router = APIRouter(prefix="/expense-categories", tags=["Expense Categories"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@router.post("/", response_model=ExpenseCategoryOut)
def create(category: ExpenseCategoryCreate, db: Session = Depends(get_db)):
    return create_expense_category(db, category)

@router.get("/", response_model=list[ExpenseCategoryOut])
def read_all(db: Session = Depends(get_db)):
    return get_expense_categories(db)

@router.get("/{category_id}", response_model=ExpenseCategoryOut)
def read_one(category_id: int, db: Session = Depends(get_db)):
    category = get_expense_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.put("/{category_id}", response_model=ExpenseCategoryOut)
def update(category_id: int, category: ExpenseCategoryUpdate, db: Session = Depends(get_db)):
    updated = update_expense_category(db, category_id, category)
    if not updated:
        raise HTTPException(status_code=404, detail="Category not found")
    return updated

@router.delete("/{category_id}", response_model=ExpenseCategoryOut)
def delete(category_id: int, db: Session = Depends(get_db)):
    deleted = delete_expense_category(db, category_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Category not found")
    return deleted
