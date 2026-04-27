from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import Base, engine
import os
import uuid
import shutil
from datetime import date
from typing import List

# ---------------------------------------------------
# ✅ Import All Routers
# ---------------------------------------------------
from routes.category_routes import router as category_router
from routes.unit_routes import router as unit_router
from routes.product_routes import router as product_router

from routes.customer_ledger_routes import router as customer_ledger_router
from routes.customer_routes import router as customer_router

from routes.expense_category_route import router as expense_category_router
from routes.expense_route import router as expense_router

from routes.permission_route import router as permission_router
from routes.role_route import router as role_router
from routes.role_permission_route import router as role_permission_router

from routes.supplier_route import router as supplier_router
from routes.supplier_ledger_routes import router as supplier_ledger_router

from routes.branch_route import router as branch_router

from routes.purchase_order_route import router as purchase_order_router
from routes.purchase_order_item_route import router as purchase_order_item_router
from routes.purchase_payment_route import router as purchase_payment_router

from routes.sales_order_route import router as sales_order_router
from routes.sales_order_item_route import router as sales_order_item_router
from routes.sales_payment_route import router as sales_payment_router

from routes.sales_return_route import router as sales_return_router
from routes.sales_return_item_route import router as sales_return_item_router
from routes.sales_return_payment_route import router as sales_return_payment_router

from routes.stock_adjustment_route import router as stock_adjustment_router
from routes.stock_adjustment_item_route import router as stock_adjustment_item_router

from routes.user_route import router as user_router
from routes.user_branch_access_route import router as user_branch_access_router

from routes.company_route import router as company_router
from routes.customer_invoice_route import router as customer_invoice_router
from routes.report_routes import router as report_router

# ---------------------------------------------------
# ✅ AUTH ROUTERS (Already imported)
# ---------------------------------------------------
from routes.auth import router as auth_router
from routes.mobile_auth import router as mobile_auth_router  # ✅ This handles login

# ---------------------------------------------------
# 🆕 MOBILE ROUTERS
# ---------------------------------------------------
from routes.mobile_category import router as mobile_category_router
from routes.mobile_category_products import router as mobile_category_products_router
from routes.product_search import router as product_search_router

# ---------------------------------------------------
# CUSTOMER PRICE HISTORY
# ---------------------------------------------------
from routes.customer_price_history import router as customer_price_history_router

# ---------------------------------------------------
# SHOP ROUTER
# ---------------------------------------------------
from routes.shop import router as shop_router

# ---------------------------------------------------
# ✅ LOAD PASS ROUTER (NEW)
# ---------------------------------------------------
from routes.load_pass import router as load_pass_router

# ---------------------------------------------------
# ✅ INIT APP
# ---------------------------------------------------
app = FastAPI(
    title="POS API Starter",
    description="Complete POS System API with Mobile Support",
    version="2.0.0"
)

# ---------------------------------------------------
# DB CREATE TABLES
# ---------------------------------------------------
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------
# CORS
# ---------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------
# ROUTERS LIST (Mobile auth already included)
# ---------------------------------------------------
routers = [

    # Setup
    company_router,
    branch_router,

    # Users & Roles
    user_router,
    role_router,
    permission_router,
    role_permission_router,
    user_branch_access_router,

    # Masters
    category_router,
    unit_router,
    product_router,
    customer_router,
    supplier_router,

    # Shop
    shop_router,

    # Mobile APIs (✅ Login will work from mobile_auth_router)
    mobile_auth_router,  # <-- This contains login endpoint
    mobile_category_router,
    mobile_category_products_router,
    product_search_router,

    # Customer Price History
    customer_price_history_router,

    # ✅ Load Pass (NEW)
    load_pass_router,

    # Transactions
    purchase_order_router,
    purchase_order_item_router,
    purchase_payment_router,

    sales_order_router,
    sales_order_item_router,
    sales_payment_router,

    sales_return_router,
    sales_return_item_router,
    sales_return_payment_router,

    # Ledgers
    customer_ledger_router,
    supplier_ledger_router,

    # Expenses
    expense_category_router,
    expense_router,

    # Inventory
    stock_adjustment_router,
    stock_adjustment_item_router,

    # Invoice & Reports
    customer_invoice_router,
    report_router,

    # Auth (Web)
    auth_router,
]

# ---------------------------------------------------
# INCLUDE ROUTERS
# ---------------------------------------------------
for router in routers:
    app.include_router(router)

print(f"✅ All routers loaded successfully. Total routers: {len(routers)}")
print(f"✅ Mobile auth router included - Login endpoint available at /mobile/auth/login")
print(f"✅ Load pass router included - Endpoints: /load-pass/ and /load-pass/product/{{product_id}}/orders")

# ---------------------------------------------------
# STATIC FILES & UPLOAD DIRECTORIES
# ---------------------------------------------------
# Create necessary directories
os.makedirs("uploads/logos", exist_ok=True)
os.makedirs("uploads/products", exist_ok=True)
os.makedirs("uploads/categories", exist_ok=True)
os.makedirs("assets/images", exist_ok=True)

# Mount static directories
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# ---------------------------------------------------
# IMAGE UPLOAD ENDPOINTS
# ---------------------------------------------------
@app.post("/upload/")
async def upload_image(
    file: UploadFile = File(...),
    folder: str = "general"
):
    """Upload image for categories, products, or shops"""
    try:
        allowed_folders = ["categories", "products", "logos", "general"]
        if folder not in allowed_folders:
            folder = "general"
        
        upload_folder = f"uploads/{folder}"
        os.makedirs(upload_folder, exist_ok=True)
        
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        max_size = 5 * 1024 * 1024
        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: 5MB"
            )
        
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_location = os.path.join(upload_folder, unique_filename)
        
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)
        
        file_url = f"/uploads/{folder}/{unique_filename}"
        return {"file_url": file_url, "success": True, "folder": folder}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/upload/category-image/")
async def upload_category_image(file: UploadFile = File(...)):
    """Upload category image specifically"""
    try:
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        max_size = 5 * 1024 * 1024
        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: 5MB"
            )
        
        unique_filename = f"category_{uuid.uuid4().hex}_{int(date.today().timestamp())}{file_extension}"
        file_location = f"uploads/categories/{unique_filename}"
        
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)
        
        file_url = f"/uploads/categories/{unique_filename}"
        return {"file_url": file_url, "success": True}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/upload-multiple/")
async def upload_multiple_images(files: List[UploadFile] = File(...)):
    """Upload multiple shop images"""
    try:
        uploaded_files = []
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        
        for file in files:
            file_extension = os.path.splitext(file.filename)[1].lower()
            
            if file_extension not in allowed_extensions:
                continue
                
            unique_filename = f"{uuid.uuid4().hex}{file_extension}"
            file_location = f"assets/images/{unique_filename}"
            
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)
            
            uploaded_files.append({
                "original_name": file.filename,
                "file_url": f"/assets/images/{unique_filename}"
            })
        
        return {"files": uploaded_files, "count": len(uploaded_files)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.delete("/upload/{filename}")
async def delete_uploaded_image(filename: str, folder: str = "general"):
    """Delete uploaded image from specified folder"""
    try:
        if ".." in filename or "/" in filename or "\\" in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        allowed_folders = ["categories", "products", "logos", "images", "general"]
        if folder not in allowed_folders:
            folder = "general"
        
        if folder in ["categories", "products", "logos"]:
            file_path = f"uploads/{folder}/{filename}"
        else:
            file_path = f"assets/{folder}/{filename}"
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return {"message": "File deleted successfully", "filename": filename, "folder": folder}
        else:
            raise HTTPException(status_code=404, detail="File not found")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")

# ---------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------
@app.get("/")
def health():
    return {
        "status": "ok",
        "message": "POS API is running 🎉",
        "version": "2.0.0",
        "total_routers": len(routers),
        "date": date.today().isoformat()
    }

@app.get("/ping")
def ping():
    return {"message": "pong", "date": date.today().isoformat()}

@app.get("/routes")
def list_routes():
    return [
        {"path": r.path, "methods": list(r.methods)}
        for r in app.routes if hasattr(r, "methods")
    ]

# ---------------------------------------------------
# RUN SERVER
# ---------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)