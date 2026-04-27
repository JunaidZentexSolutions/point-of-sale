from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import os
import uuid
import shutil

from database import SessionLocal
from schemas.product import ProductCreate, ProductUpdate, Product
from services.product_service import (
    create_product,
    list_products,
    get_product,
    update_product,
    delete_product,
    get_last_sold_price_for_customer,
    get_products_by_category
)

router = APIRouter(prefix="/products", tags=["Products"])

# ------------------------------------------------------
# DB Dependency
# ------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------
# Save Image Helper (UPDATED)
# ------------------------------------------------------
UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_product_image(file: Optional[UploadFile]) -> Optional[str]:
    """Save uploaded product image and return file path"""
    if not file or not file.filename:
        return None
    
    # Get file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    # Validate file type
    allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_extension} not allowed. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Validate file size (max 5MB)
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    max_size = 5 * 1024 * 1024  # 5MB
    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail="File too large. Max size: 5MB"
        )
    
    # Generate unique filename with product prefix
    unique_filename = f"product_{uuid.uuid4().hex}_{int(datetime.now().timestamp())}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        # Return relative path for database
        return f"uploads/products/{unique_filename}"
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save image: {str(e)}"
        )

def delete_old_product_image(image_path: Optional[str]):
    """Delete old product image file if exists"""
    if image_path and os.path.exists(image_path):
        try:
            os.remove(image_path)
        except Exception:
            pass


# ------------------------------------------------------
# CREATE PRODUCT (UPDATED)
# ------------------------------------------------------
@router.post("/", response_model=Product)
async def create(
    name: str = Form(...),
    category_id: Optional[int] = Form(None),
    unit_id: Optional[int] = Form(None),
    purchase_price: Optional[float] = Form(0.0),
    selling_price: float = Form(...),
    stock_quantity: Optional[int] = Form(0),
    is_active: Optional[bool] = Form(True),
    low_stock_threshold: Optional[int] = Form(0),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    # Save image if uploaded
    image_path = await save_product_image(image) if image else None

    data = ProductCreate(
        name=name,
        category_id=category_id,
        unit_id=unit_id,
        purchase_price=purchase_price,
        selling_price=selling_price,
        stock_quantity=stock_quantity,
        is_active=is_active,
        low_stock_threshold=low_stock_threshold,
        image_path=image_path,  # ✅ Fixed field name
    )

    return create_product(data, db)


# ------------------------------------------------------
# GET ALL PRODUCTS
# ------------------------------------------------------
@router.get("/", response_model=List[Product])
def get_all(db: Session = Depends(get_db)):
    return list_products(db)


# ------------------------------------------------------
# GET PRODUCT BY ID
# ------------------------------------------------------
@router.get("/{product_id}", response_model=Product)
def get_one(product_id: int, db: Session = Depends(get_db)):
    return get_product(product_id, db)


# ------------------------------------------------------
# MOBILE API: PRODUCTS BY CATEGORY
# ------------------------------------------------------
@router.get("/category/{category_id}", response_model=List[Product])
def products_by_category(category_id: int, db: Session = Depends(get_db)):
    return get_products_by_category(category_id, db)


# ------------------------------------------------------
# LAST SOLD PRICE (Customer Wise)
# ------------------------------------------------------
@router.get("/{product_id}/last-price")
def last_price(
    product_id: int, 
    customer_id: int = Query(...), 
    db: Session = Depends(get_db)
):
    product = get_product(product_id, db)
    price = get_last_sold_price_for_customer(product_id, customer_id, db)

    return {
        "product_id": product_id,
        "customer_id": customer_id,
        "last_price": price
    }


# ------------------------------------------------------
# UPDATE PRODUCT (UPDATED)
# ------------------------------------------------------
@router.put("/{product_id}", response_model=Product)
async def update(
    product_id: int,
    name: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    unit_id: Optional[int] = Form(None),
    purchase_price: Optional[float] = Form(0.0),
    selling_price: Optional[float] = Form(None),
    stock_quantity: Optional[int] = Form(0),
    is_active: Optional[bool] = Form(True),
    low_stock_threshold: Optional[int] = Form(0),
    image: Optional[UploadFile] = File(None),
    remove_image: Optional[str] = Form(None),  # ✅ New field to remove image
    db: Session = Depends(get_db)
):
    # Get existing product first
    existing_product = get_product(product_id, db)
    
    # Handle image update
    image_path = None
    
    if remove_image == "true":
        # Remove existing image
        delete_old_product_image(existing_product.image_path)
        image_path = None
    elif image and image.filename:
        # Save new image and delete old one
        new_image_path = await save_product_image(image)
        if new_image_path:
            delete_old_product_image(existing_product.image_path)
            image_path = new_image_path
    else:
        # Keep existing image
        image_path = existing_product.image_path

    # Prepare update data (only include fields that are provided)
    data = ProductUpdate(
        name=name if name is not None else existing_product.name,
        category_id=category_id if category_id is not None else existing_product.category_id,
        unit_id=unit_id if unit_id is not None else existing_product.unit_id,
        purchase_price=purchase_price if purchase_price is not None else existing_product.purchase_price,
        selling_price=selling_price if selling_price is not None else existing_product.selling_price,
        stock_quantity=stock_quantity if stock_quantity is not None else existing_product.stock_quantity,
        is_active=is_active if is_active is not None else existing_product.is_active,
        low_stock_threshold=low_stock_threshold if low_stock_threshold is not None else existing_product.low_stock_threshold,
        image_path=image_path,
    )

    return update_product(product_id, data, db)


# ------------------------------------------------------
# DELETE PRODUCT (UPDATED - with image cleanup)
# ------------------------------------------------------
@router.delete("/{product_id}")
def delete(product_id: int, db: Session = Depends(get_db)):
    # Get product first to delete image
    product = get_product(product_id, db)
    
    # Delete image file if exists
    if product.image_path:
        delete_old_product_image(product.image_path)
    
    return delete_product(product_id, db)