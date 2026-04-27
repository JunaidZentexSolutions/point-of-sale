from sqlalchemy.orm import Session
from models.product_image import ProductImage
from fastapi import HTTPException
from typing import List

def upload_images(product_id: int, files: list, db: Session) -> List[ProductImage]:
    images = []
    for f in files:
        img = ProductImage(product_id=product_id, image_path=f.filename)
        db.add(img)
        images.append(img)
    db.commit()
    for img in images:
        db.refresh(img)
    return images

def get_images(product_id: int, db: Session) -> List[ProductImage]:
    return db.query(ProductImage).filter(ProductImage.product_id == product_id).all()

def delete_image(image_id: int, db: Session):
    img = db.query(ProductImage).filter(ProductImage.id == image_id).first()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")
    db.delete(img)
    db.commit()
    return {"detail": "Image deleted"}

def set_primary_image(image_id: int, db: Session):
    img = db.query(ProductImage).filter(ProductImage.id == image_id).first()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    # Reset previous primary
    db.query(ProductImage).filter(ProductImage.product_id == img.product_id).update({"is_primary": False})
    img.is_primary = True
    db.commit()
    db.refresh(img)
    return img
