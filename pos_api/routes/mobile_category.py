from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from schemas.category import CategoryResponse
from services.category_service import get_categories

router = APIRouter(
    prefix="/mobile/categories",
    tags=["Mobile Categories"]
)

# 📱 GET ALL CATEGORIES (Mobile App)
@router.get("/", response_model=List[CategoryResponse])
def get_all_categories(db: Session = Depends(get_db)):

    categories = get_categories(db)

    return categories