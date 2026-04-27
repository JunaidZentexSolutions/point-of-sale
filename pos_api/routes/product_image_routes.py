from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from database import SessionLocal
from services.product_image_service import upload_images, get_images, delete_image, set_primary_image
from typing import List

router = APIRouter(prefix="/product-images", tags=["Product Images"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{product_id}", response_model=List[dict])
async def upload(product_id: int, files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    # Save files locally
    saved_files = []
    for file in files:
        path = f"uploads/{file.filename}"
        with open(path, "wb") as f:
            f.write(file.file.read())
        saved_files.append(type("FileObj", (), {"filename": path})())
    return upload_images(product_id, saved_files, db)

@router.get("/{product_id}")
def fetch_images(product_id: int, db: Session = Depends(get_db)):
    return get_images(product_id, db)

@router.delete("/{image_id}")
def remove_image(image_id: int, db: Session = Depends(get_db)):
    return delete_image(image_id, db)

@router.put("/{image_id}/primary")
def mark_primary(image_id: int, db: Session = Depends(get_db)):
    return set_primary_image(image_id, db)
