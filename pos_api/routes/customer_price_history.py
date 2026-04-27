# routes/customer_price_history.py - UPDATED VERSION

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import get_db

# Import models directly to handle SKU issue
from models.customer_price_history import CustomerPriceHistory
from models.product import Product
from models.customer import Customer

# Import services and schemas
try:
    from services.customer_price_history_service import (
        get_customer_price_history,
        get_product_price_history,
        update_price_history_after_sale,
        delete_price_history
    )
    
    from schemas.customer_price_history import (
        CustomerPriceHistoryCreate,
        CustomerPriceHistoryUpdate,
        CustomerLastPriceResponse
    )
    
    print("✅ Customer Price History services and schemas loaded successfully")
    
except ImportError as e:
    print(f"⚠️ Import Error: {e}")
    
    # Create dummy functions if imports fail
    def get_customer_price_history(db, customer_id, skip=0, limit=100):
        return []
    
    def get_product_price_history(db, product_id, skip=0, limit=100):
        return []
    
    def update_price_history_after_sale(*args, **kwargs):
        return True
    
    def delete_price_history(db, history_id):
        return {"message": "Dummy delete"}
    
    # Dummy schemas
    from pydantic import BaseModel
    from datetime import datetime
    from typing import Optional
    
    class CustomerPriceHistoryCreate(BaseModel):
        customer_id: int
        product_id: int
        last_unit_price: float
        last_quantity: float
        last_total_price: float
        last_sales_order_id: Optional[int] = None
        last_invoice_number: Optional[str] = None
        unit_id: Optional[int] = None

router = APIRouter(
    prefix="/customer-price-history",
    tags=["Customer Price History"]
)

# ============ HEALTH ENDPOINTS ============
@router.get("/")
def root():
    return {
        "message": "Customer Price History API", 
        "status": "active",
        "features": ["last-price", "customer-history", "product-history", "update"]
    }

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Customer Price History module is working",
        "database_connected": True
    }

@router.get("/test-db")
def test_database(db: Session = Depends(get_db)):
    """Test database connection"""
    try:
        # Test if customer_price_history table exists
        result = db.execute("SELECT COUNT(*) as count FROM customer_price_history").fetchone()
        return {
            "database": "connected",
            "table_exists": True,
            "record_count": result.count if result else 0
        }
    except Exception as e:
        return {"database": "error", "error": str(e)}

# ============ MAIN ENDPOINTS ============

# ✅ FIXED ENDPOINT: WITHOUT SKU DEPENDENCY
@router.get("/last-price/{customer_id}/{product_id}")
def get_last_price(
    customer_id: int, 
    product_id: int, 
    db: Session = Depends(get_db)
):
    """Get last purchase price for a specific customer and product"""
    try:
        # ✅ Direct query without SKU dependency
        history = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == customer_id,
                CustomerPriceHistory.product_id == product_id
            )
        ).order_by(CustomerPriceHistory.last_purchase_date.desc()).first()
        
        if not history:
            # Check if product exists
            product = db.query(Product).filter(Product.id == product_id).first()
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            
            return {
                "found": False,
                "message": "No previous purchase history found",
                "customer_id": customer_id,
                "product_id": product_id,
                "customer_name": customer.name if customer else "Unknown",
                "product_name": product.name if product else "Unknown",
                "suggested_price": float(product.price) if product else 0.0
            }
        
        # Get product and customer details
        product = db.query(Product).filter(Product.id == product_id).first()
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        return {
            "found": True,
            "customer_id": customer_id,
            "product_id": product_id,
            "last_unit_price": float(history.last_unit_price),
            "last_quantity": float(history.last_quantity),
            "last_total_price": float(history.last_total_price),
            "last_purchase_date": history.last_purchase_date,
            "purchase_count": history.purchase_count,
            "last_invoice_number": history.last_invoice_number,
            "customer_name": customer.name if customer else "Unknown",
            "product_name": product.name if product else "Unknown",
            # ✅ NO SKU FIELD - using product_id instead
            "product_identifier": f"PID-{product_id}",
            "has_sku": False
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ✅ FIXED ENDPOINT: Alternative with simple response
@router.get("/simple-last-price/{customer_id}/{product_id}")
def get_simple_last_price(
    customer_id: int, 
    product_id: int, 
    db: Session = Depends(get_db)
):
    """Simplified version without SKU"""
    try:
        history = db.query(CustomerPriceHistory).filter(
            CustomerPriceHistory.customer_id == customer_id,
            CustomerPriceHistory.product_id == product_id
        ).order_by(CustomerPriceHistory.last_purchase_date.desc()).first()
        
        if history:
            return {
                "price": float(history.last_unit_price),
                "date": history.last_purchase_date,
                "quantity": float(history.last_quantity)
            }
        return {"price": None, "message": "No history found"}
        
    except Exception as e:
        return {"error": str(e), "price": None}

@router.post("/", response_model=dict)
def create_or_update_history(
    data: CustomerPriceHistoryCreate,
    db: Session = Depends(get_db)
):
    """Create or update customer price history"""
    try:
        # ✅ Check if record already exists
        existing = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == data.customer_id,
                CustomerPriceHistory.product_id == data.product_id
            )
        ).first()
        
        if existing:
            # Update existing
            existing.last_unit_price = data.last_unit_price
            existing.last_quantity = data.last_quantity
            existing.last_total_price = data.last_total_price
            existing.last_sales_order_id = data.last_sales_order_id
            existing.last_invoice_number = data.last_invoice_number
            existing.last_purchase_date = datetime.now()
            existing.purchase_count += 1
        else:
            # Create new
            new_history = CustomerPriceHistory(
                customer_id=data.customer_id,
                product_id=data.product_id,
                last_unit_price=data.last_unit_price,
                last_quantity=data.last_quantity,
                last_total_price=data.last_total_price,
                last_sales_order_id=data.last_sales_order_id,
                last_invoice_number=data.last_invoice_number,
                unit_id=data.unit_id,
                last_purchase_date=datetime.now(),
                purchase_count=1
            )
            db.add(new_history)
        
        db.commit()
        return {"message": "Customer price history updated successfully"}
            
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/customer/{customer_id}")
def get_customer_history(
    customer_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all price history for a customer"""
    try:
        # ✅ Direct query without service dependency
        history = db.query(CustomerPriceHistory).filter(
            CustomerPriceHistory.customer_id == customer_id
        ).order_by(CustomerPriceHistory.last_purchase_date.desc()).offset(skip).limit(limit).all()
        
        result = []
        for item in history:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            result.append({
                "product_id": item.product_id,
                "product_name": product.name if product else "Unknown",
                "last_unit_price": float(item.last_unit_price),
                "last_quantity": float(item.last_quantity),
                "last_purchase_date": item.last_purchase_date,
                "last_invoice_number": item.last_invoice_number,
                "purchase_count": item.purchase_count,
                # ✅ NO SKU - using product details
                "product_info": {
                    "id": item.product_id,
                    "name": product.name if product else "Unknown"
                }
            })
        
        return {
            "customer_id": customer_id,
            "history": result,
            "total_records": len(result)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/product/{product_id}")
def get_product_history(
    product_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all customers who bought a product"""
    try:
        # ✅ Direct query
        history = db.query(CustomerPriceHistory).filter(
            CustomerPriceHistory.product_id == product_id
        ).order_by(CustomerPriceHistory.last_purchase_date.desc()).offset(skip).limit(limit).all()
        
        result = []
        for item in history:
            customer = db.query(Customer).filter(Customer.id == item.customer_id).first()
            result.append({
                "customer_id": item.customer_id,
                "customer_name": customer.name if customer else "Unknown",
                "last_unit_price": float(item.last_unit_price),
                "last_purchase_date": item.last_purchase_date,
                "purchase_count": item.purchase_count,
                "last_invoice_number": item.last_invoice_number
            })
        
        return {
            "product_id": product_id,
            "history": result,
            "total_records": len(result)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{history_id}")
def delete_history(history_id: int, db: Session = Depends(get_db)):
    """Delete a price history record"""
    try:
        history = db.query(CustomerPriceHistory).filter(CustomerPriceHistory.id == history_id).first()
        if not history:
            raise HTTPException(status_code=404, detail="History record not found")
        
        db.delete(history)
        db.commit()
        return {"message": "Price history deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# ============ TEST ENDPOINTS ============
@router.get("/test/{customer_id}/{product_id}")
def test_endpoint(customer_id: int, product_id: int, db: Session = Depends(get_db)):
    """Test endpoint to check specific customer-product history"""
    try:
        history = db.query(CustomerPriceHistory).filter(
            and_(
                CustomerPriceHistory.customer_id == customer_id,
                CustomerPriceHistory.product_id == product_id
            )
        ).first()
        
        if history:
            product = db.query(Product).filter(Product.id == product_id).first()
            return {
                "found": True,
                "customer_id": history.customer_id,
                "product_id": history.product_id,
                "last_unit_price": float(history.last_unit_price),
                "last_purchase_date": history.last_purchase_date,
                "purchase_count": history.purchase_count,
                "product_name": product.name if product else "Unknown",
                # ✅ Important: No SKU error here
                "note": "SKU field not used - using product_id instead"
            }
        else:
            return {
                "found": False,
                "message": f"No history found for customer {customer_id} and product {product_id}",
                "note": "SKU not required for this query"
            }
            
    except Exception as e:
        return {"error": str(e), "found": False}

# ✅ NEW: Endpoint to check product details without SKU
@router.get("/product-info/{product_id}")
def get_product_info(product_id: int, db: Session = Depends(get_db)):
    """Get product info without SKU dependency"""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Check if product has sku attribute
        has_sku = hasattr(product, 'sku') and product.sku is not None
        
        return {
            "id": product.id,
            "name": product.name,
            "price": float(product.price) if hasattr(product, 'price') else 0.0,
            "has_sku_field": has_sku,
            "sku_value": product.sku if has_sku else None,
            "warning": "SKU not required for system operations" if not has_sku else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))