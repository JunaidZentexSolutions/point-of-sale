from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from schemas.product import Product as ProductSchema
from services.product_service import search_products

router = APIRouter(
    prefix="/mobile/products",
    tags=["Mobile Product Search"]
)

# ---------------------------------------------------
# 🔍 SEARCH PRODUCTS (Mobile)
# ---------------------------------------------------
@router.get("/search", response_model=List[ProductSchema])
def search_products_api(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    products = search_products(query, db)

    return products