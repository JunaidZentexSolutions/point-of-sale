from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.shop import Shop
from schemas.shop import ShopCreate, ShopUpdate

def get_shops(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Shop).offset(skip).limit(limit).all()

def get_shop_by_id(shop_id: int, db: Session):
    shop = db.query(Shop).filter(Shop.id == shop_id).first()
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shop with ID {shop_id} not found"
        )
    return shop

def create_shop(shop: ShopCreate, db: Session):
    # ✅ ShopCreate mein user_id field hai, jo automatically Shop model mein set ho jayegi
    new_shop = Shop(**shop.dict())
    db.add(new_shop)
    db.commit()
    db.refresh(new_shop)
    return new_shop

def update_shop(shop_id: int, shop: ShopUpdate, db: Session):
    db_shop = db.query(Shop).filter(Shop.id == shop_id).first()
    if not db_shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shop with ID {shop_id} not found"
        )
    # ✅ ShopUpdate mein user_id optional hai, agar bheja gaya to update ho jayegi
    update_data = shop.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_shop, key, value)
    db.commit()
    db.refresh(db_shop)
    return db_shop

def delete_shop(shop_id: int, db: Session):
    shop = db.query(Shop).filter(Shop.id == shop_id).first()
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shop with ID {shop_id} not found"
        )
    db.delete(shop)
    db.commit()
    return {
        "message": "Shop deleted successfully",
        "deleted_shop": {
            "id": shop_id,
            "name": shop.name
        }
    }