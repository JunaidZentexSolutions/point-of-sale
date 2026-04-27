from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from schemas.product import Product as ProductSchema
from services.product_service import get_products_by_category

router = APIRouter(
    prefix="/mobile/category-products",
    tags=["Mobile Category Products"]
)

@router.get("/{category_id}", response_model=List[ProductSchema])
def category_products(category_id: int, db: Session = Depends(get_db)):

    products = get_products_by_category(category_id, db)

    if not products:
        raise HTTPException(status_code=404, detail="No products found")

    return products