from sqlalchemy.orm import Session
from models.expense_category import ExpenseCategory
from schemas.expense_category import ExpenseCategoryCreate, ExpenseCategoryUpdate

def create_expense_category(db: Session, category: ExpenseCategoryCreate):
    db_category = ExpenseCategory(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def get_expense_categories(db: Session):
    return db.query(ExpenseCategory).all()

def get_expense_category(db: Session, category_id: int):
    return db.query(ExpenseCategory).filter(ExpenseCategory.id == category_id).first()

def update_expense_category(db: Session, category_id: int, category: ExpenseCategoryUpdate):
    db_category = get_expense_category(db, category_id)
    if not db_category:
        return None
    for key, value in category.dict(exclude_unset=True).items():
        setattr(db_category, key, value)
    db.commit()
    db.refresh(db_category)
    return db_category

def delete_expense_category(db: Session, category_id: int):
    db_category = get_expense_category(db, category_id)
    if not db_category:
        return None
    db.delete(db_category)
    db.commit()
    return db_category
