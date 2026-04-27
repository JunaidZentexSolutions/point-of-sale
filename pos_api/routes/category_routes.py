from fastapi import APIRouter, Depends, status, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
import uuid
from datetime import datetime

from database import get_db
from models.category import Category
from schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from services.category_service import (
    get_categories,
    get_category_by_id,
    update_category,
    delete_category
)

router = APIRouter(
    prefix="/categories",
    tags=["categories"]
)

# Upload directory setup
UPLOAD_DIR = "uploads/categories"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_image(file: Optional[UploadFile]) -> Optional[str]:
    """Save uploaded image and return file path"""
    if not file or not file.filename:
        return None
    
    # ✅ File extension nikalna (IMPORTANT)
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    # Validate file type
    allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file_extension} not allowed. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # ✅ Unique filename WITH extension (pehle extension missing tha)
    unique_filename = f"category_{uuid.uuid4().hex}_{int(datetime.now().timestamp())}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Validate file size (max 5MB)
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    max_size = 5 * 1024 * 1024  # 5MB
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: 5MB"
        )
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return f"uploads/categories/{unique_filename}"
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save image: {str(e)}"
        )

def delete_old_image(image_path: Optional[str]):
    """Delete old image file if exists"""
    if image_path and os.path.exists(image_path):
        try:
            os.remove(image_path)
        except Exception:
            pass

@router.get("/", response_model=List[CategoryResponse])
def read_categories(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_categories(db, skip=skip, limit=limit)

@router.get("/{category_id}", response_model=CategoryResponse)
def read_category(category_id: int, db: Session = Depends(get_db)):
    return get_category_by_id(category_id, db)

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_new_category(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    is_active: bool = Form(True),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(Category.name == name).first()
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{name}' already exists"
        )
    
    image_path = await save_image(image)
    
    new_category = Category(
        name=name,
        description=description,
        image=image_path,
        is_active=is_active
    )
    
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@router.put("/{category_id}", response_model=CategoryResponse)
async def update_existing_category(
    category_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    is_active: Optional[bool] = Form(None),
    image: Optional[UploadFile] = File(None),
    remove_image: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(Category.id == category_id).first()
    if not existing_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    
    if name and name != existing_category.name:
        name_exists = db.query(Category).filter(
            Category.name == name,
            Category.id != category_id
        ).first()
        if name_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with name '{name}' already exists"
            )
    
    if name is not None:
        existing_category.name = name
    if description is not None:
        existing_category.description = description
    if is_active is not None:
        existing_category.is_active = is_active
    
    if remove_image == "true":
        delete_old_image(existing_category.image)
        existing_category.image = None
    elif image and image.filename:
        new_image_path = await save_image(image)
        if new_image_path:
            delete_old_image(existing_category.image)
            existing_category.image = new_image_path
    
    existing_category.updated_at = datetime.now()
    db.commit()
    db.refresh(existing_category)
    return existing_category

@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
def delete_existing_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found"
        )
    
    if category.image:
        delete_old_image(category.image)
    
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}