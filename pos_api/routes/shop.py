from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from schemas.shop import ShopCreate, ShopUpdate, ShopResponse
from services.shop_service import (
    get_shops,
    get_shop_by_id,
    create_shop,
    update_shop,
    delete_shop
)

router = APIRouter(
    prefix="/shops",
    tags=["shops"]
)

@router.get("/", response_model=List[ShopResponse])
def read_shops(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_shops(db, skip=skip, limit=limit)


@router.get("/{shop_id}", response_model=ShopResponse)
def read_shop(shop_id: int, db: Session = Depends(get_db)):
    return get_shop_by_id(shop_id, db)


@router.post("/", response_model=ShopResponse, status_code=status.HTTP_201_CREATED)
def create_new_shop(shop: ShopCreate, db: Session = Depends(get_db)):
    # ShopCreate already has user_id field
    return create_shop(shop, db)


@router.put("/{shop_id}", response_model=ShopResponse)
def update_existing_shop(shop_id: int, shop: ShopUpdate, db: Session = Depends(get_db)):
    return update_shop(shop_id, shop, db)


@router.delete("/{shop_id}", status_code=status.HTTP_200_OK)
def delete_existing_shop(shop_id: int, db: Session = Depends(get_db)):
    return delete_shop(shop_id, db)