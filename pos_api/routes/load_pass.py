from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from typing import List, Optional
from datetime import date
from services.load_pass_service import (
    get_load_pass_aggregated,
    get_product_order_details
)
from schemas.load_pass import (
    LoadPassFilters,
    LoadPassResponse,
    LoadPassProduct,
    LoadPassProductDetailResponse,
    LoadPassOrderItemDetail
)

router = APIRouter(prefix="/load-pass", tags=["Load Pass"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=LoadPassResponse)
def get_load_pass_report(
    start_date: date = Query(...),
    end_date: date = Query(...),
    user_ids: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    user_id_list = None
    if user_ids:
        try:
            user_id_list = [int(x.strip()) for x in user_ids.split(",")]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user_ids format")

    filters = LoadPassFilters(start_date=start_date, end_date=end_date, user_ids=user_id_list)
    products = get_load_pass_aggregated(db, start_date, end_date, user_id_list)
    product_objs = [LoadPassProduct(**p) for p in products]
    return LoadPassResponse(filters=filters, products=product_objs)

@router.get("/product/{product_id}/orders", response_model=LoadPassProductDetailResponse)
def get_product_orders(
    product_id: int,
    start_date: date = Query(...),
    end_date: date = Query(...),
    user_ids: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    user_id_list = None
    if user_ids:
        try:
            user_id_list = [int(x.strip()) for x in user_ids.split(",")]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user_ids format")

    from models.product import Product
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    orders_data = get_product_order_details(db, product_id, start_date, end_date, user_id_list)
    order_items = [LoadPassOrderItemDetail(**o) for o in orders_data]
    return LoadPassProductDetailResponse(
        product_id=product_id,
        product_name=product.name,
        orders=order_items
    )