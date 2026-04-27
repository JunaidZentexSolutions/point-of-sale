from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

router = APIRouter(prefix="/customer-price-history", tags=["Customer Price History"])

# Try to import everything with error handling
try:
    from database import get_db
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    print("⚠️ database.get_db not available")

try:
    from models.customer_price_history import CustomerPriceHistory
    CUSTOMER_PRICE_HISTORY_MODEL_AVAILABLE = True
except ImportError:
    CUSTOMER_PRICE_HISTORY_MODEL_AVAILABLE = False
    print("⚠️ CustomerPriceHistory model not available")

try:
    from models.customer import Customer
    CUSTOMER_MODEL_AVAILABLE = True
except ImportError:
    CUSTOMER_MODEL_AVAILABLE = False
    print("⚠️ Customer model not available")

try:
    from models.product import Product
    PRODUCT_MODEL_AVAILABLE = True
except ImportError:
    PRODUCT_MODEL_AVAILABLE = False
    print("⚠️ Product model not available")

try:
    from sqlalchemy import and_
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    print("⚠️ SQLAlchemy not available")

# -------------------------------------------------------
# 1. Health Check
# -------------------------------------------------------
@router.get("/health")
def health_check():
    return {
        "status": "Customer Price History service is running",
        "timestamp": datetime.now().isoformat(),
        "dependencies": {
            "database": DB_AVAILABLE,
            "customer_price_history_model": CUSTOMER_PRICE_HISTORY_MODEL_AVAILABLE,
            "customer_model": CUSTOMER_MODEL_AVAILABLE,
            "product_model": PRODUCT_MODEL_AVAILABLE,
            "sqlalchemy": SQLALCHEMY_AVAILABLE
        }
    }

# -------------------------------------------------------
# 2. Simple Test Endpoint
# -------------------------------------------------------
@router.get("/test")
def test_endpoint():
    return {
        "message": "Customer Price History API is working",
        "version": "1.0",
        "endpoints": [
            "/health",
            "/test",
            "/last-price",
            "/customer/{customer_id}",
            "/product/{product_id}"
        ]
    }

# Only add DB-dependent endpoints if all dependencies are available
if all([DB_AVAILABLE, CUSTOMER_PRICE_HISTORY_MODEL_AVAILABLE, 
         CUSTOMER_MODEL_AVAILABLE, PRODUCT_MODEL_AVAILABLE, SQLALCHEMY_AVAILABLE]):

    # -------------------------------------------------------
    # 3. Get Last Price for Customer-Product
    # -------------------------------------------------------
    @router.get("/last-price")
    def get_customer_product_last_price(
        customer_id: int = Query(..., description="Customer ID"),
        product_id: int = Query(..., description="Product ID"),
        db: Session = Depends(get_db)
    ):
        """
        Get last purchase price for a specific customer and product
        """
        try:
            print(f"Looking for customer_id={customer_id}, product_id={product_id}")
            
            # Check if customer exists
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return {
                    "customer_id": customer_id,
                    "product_id": product_id,
                    "last_unit_price": 0.0,
                    "last_purchase_date": datetime.now().isoformat(),
                    "purchase_count": 0,
                    "product_name": "Unknown",
                    "product_sku": "N/A",
                    "customer_name": "Unknown",
                    "message": "Customer not found"
                }
            
            # Check if product exists
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                return {
                    "customer_id": customer_id,
                    "product_id": product_id,
                    "last_unit_price": 0.0,
                    "last_purchase_date": datetime.now().isoformat(),
                    "purchase_count": 0,
                    "product_name": "Unknown",
                    "product_sku": "N/A",
                    "customer_name": customer.name,
                    "message": "Product not found"
                }
            
            # Get price history
            price_history = db.query(CustomerPriceHistory).filter(
                and_(
                    CustomerPriceHistory.customer_id == customer_id,
                    CustomerPriceHistory.product_id == product_id
                )
            ).order_by(CustomerPriceHistory.last_purchase_date.desc()).first()
            
            if price_history:
                return {
                    "customer_id": customer_id,
                    "product_id": product_id,
                    "last_unit_price": float(price_history.last_unit_price),
                    "last_purchase_date": price_history.last_purchase_date.isoformat() if price_history.last_purchase_date else datetime.now().isoformat(),
                    "purchase_count": price_history.purchase_count,
                    "product_name": product.name,
                    "product_sku": product.sku or f"SKU-{product_id}",
                    "customer_name": customer.name,
                    "message": "Last price found"
                }
            else:
                # No history found, return current selling price
                return {
                    "customer_id": customer_id,
                    "product_id": product_id,
                    "last_unit_price": float(product.selling_price) if product.selling_price else 0.0,
                    "last_purchase_date": datetime.now().isoformat(),
                    "purchase_count": 0,
                    "product_name": product.name,
                    "product_sku": product.sku or f"SKU-{product_id}",
                    "customer_name": customer.name,
                    "message": "Using current price"
                }
                
        except Exception as e:
            print(f"ERROR in last-price endpoint: {str(e)}")
            import traceback
            traceback.print_exc()
            
            return {
                "customer_id": customer_id,
                "product_id": product_id,
                "last_unit_price": 0.0,
                "last_purchase_date": datetime.now().isoformat(),
                "purchase_count": 0,
                "product_name": "Error",
                "product_sku": "ERROR",
                "customer_name": "Error",
                "message": f"Error: {str(e)}"
            }

    # -------------------------------------------------------
    # 4. Get All Price History for Customer
    # -------------------------------------------------------
    @router.get("/customer/{customer_id}")
    def get_all_price_history_for_customer(
        customer_id: int,
        db: Session = Depends(get_db)
    ):
        """Get all price history for a specific customer"""
        try:
            # Check if customer exists
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                raise HTTPException(status_code=404, detail="Customer not found")
            
            # Get all price history for this customer
            price_history = db.query(CustomerPriceHistory).filter(
                CustomerPriceHistory.customer_id == customer_id
            ).order_by(CustomerPriceHistory.last_purchase_date.desc()).all()
            
            # Prepare response
            result = []
            for history in price_history:
                product = db.query(Product).filter(Product.id == history.product_id).first()
                result.append({
                    "product_id": history.product_id,
                    "product_name": product.name if product else "Unknown",
                    "product_sku": product.sku if product else "N/A",
                    "last_unit_price": float(history.last_unit_price),
                    "last_purchase_date": history.last_purchase_date.isoformat() if history.last_purchase_date else None,
                    "purchase_count": history.purchase_count,
                    "created_at": history.created_at.isoformat() if history.created_at else None
                })
            
            return {
                "customer_id": customer_id,
                "customer_name": customer.name,
                "total_records": len(price_history),
                "price_history": result
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

else:
    # If dependencies are missing, add placeholder endpoints
    @router.get("/last-price")
    def last_price_placeholder():
        return {"error": "Database dependencies not available"}
    
    @router.get("/customer/{customer_id}")
    def customer_history_placeholder():
        return {"error": "Database dependencies not available"}
    
    @router.get("/product/{product_id}")
    def product_history_placeholder():
        return {"error": "Database dependencies not available"}

# Always available endpoints
@router.get("/status")
def service_status():
    return {
        "service": "Customer Price History",
        "status": "running",
        "database_available": DB_AVAILABLE,
        "models_available": {
            "customer_price_history": CUSTOMER_PRICE_HISTORY_MODEL_AVAILABLE,
            "customer": CUSTOMER_MODEL_AVAILABLE,
            "product": PRODUCT_MODEL_AVAILABLE
        }
    }