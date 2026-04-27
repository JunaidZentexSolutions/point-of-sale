import os
from datetime import datetime
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from models.product import Product
from schemas.product import ProductCreate, ProductUpdate

# -------------------------------------
# Upload folder
# -------------------------------------
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# -------------------------------------
# Save Image
# -------------------------------------
def save_image(file: UploadFile) -> str:
    ext = os.path.splitext(file.filename)[1]
    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    return file_path


# -------------------------------------
# CREATE PRODUCT
# -------------------------------------
def create_product(data: ProductCreate, db: Session):
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


# -------------------------------------
# LIST ALL PRODUCTS
# -------------------------------------
def list_products(db: Session):
    return db.query(Product).all()


# -------------------------------------
# GET PRODUCT BY ID
# -------------------------------------
def get_product(product_id: int, db: Session):
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


# -------------------------------------
# GET PRODUCTS BY CATEGORY (🔥 MOBILE)
# -------------------------------------
def get_products_by_category(category_id: int, db: Session):
    return db.query(Product).filter(Product.category_id == category_id).all()


# -------------------------------------
# 🔥 SEARCH PRODUCTS (NEW API SUPPORT)
# -------------------------------------
def search_products(query: str, db: Session):
    products = db.query(Product).filter(
        or_(
            Product.name.ilike(f"%{query}%"),
            # Agar description nahi hai model me to ye line hata do
            getattr(Product, "description", Product.name).ilike(f"%{query}%")
        )
    ).all()

    if not products:
        raise HTTPException(status_code=404, detail="No products found")

    return products


# -------------------------------------
# UPDATE PRODUCT
# -------------------------------------
def update_product(product_id: int, data: ProductUpdate, db: Session, image: UploadFile = None):
    product = get_product(product_id, db)

    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(product, key, value)

    # Image update
    if image:
        if product.image_path and os.path.exists(product.image_path):
            os.remove(product.image_path)

        product.image_path = save_image(image)

    db.commit()
    db.refresh(product)
    return product


# -------------------------------------
# DELETE PRODUCT
# -------------------------------------
def delete_product(product_id: int, db: Session):
    product = get_product(product_id, db)

    if product.image_path and os.path.exists(product.image_path):
        os.remove(product.image_path)

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}


# -------------------------------------
# LAST SOLD PRICE (Customer wise)
# -------------------------------------
def get_last_sold_price_for_customer(product_id: int, customer_id: int, db: Session):
    from models.sales_order_item import SalesOrderItem
    from models.sales_order import SalesOrder

    last_item = (
        db.query(SalesOrderItem)
        .join(SalesOrder, SalesOrderItem.sales_order_id == SalesOrder.id)
        .filter(SalesOrderItem.product_id == product_id)
        .filter(SalesOrder.customer_id == customer_id)
        .order_by(desc(SalesOrder.order_date))
        .first()
    )

    if last_item:
        return float(last_item.unit_price)

    product = get_product(product_id, db)
    return float(product.selling_price)