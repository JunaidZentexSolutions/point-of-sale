from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.sales_order import SalesOrderCreate, SalesOrderUpdate, SalesOrderOut
from services.sales_order_service import (
    create_sales_order_from_pos,
    create_sales_order_from_mobile,
    get_sales_orders,
    get_sales_order,
    update_sales_order,
    delete_sales_order
)
from typing import Optional

router = APIRouter(prefix="/sales-orders", tags=["Sales Orders"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ POS se sale (shop_id NULL, status completed)
@router.post("/pos", response_model=SalesOrderOut)
def create_from_pos(data: SalesOrderCreate, db: Session = Depends(get_db)):
    return create_sales_order_from_pos(db, data)

# ✅ Mobile app se order – now uses customer_id, shop_id = NULL
@router.post("/mobile", response_model=SalesOrderOut, summary="Create order from Mobile App (customer based)")
def create_from_mobile(
    data: SalesOrderCreate,
    customer_id: int = Query(..., description="Customer ID from mobile app"),
    db: Session = Depends(get_db)
):
    """
    Mobile app se order create karta hai:
    - shop_id automatically NULL
    - customer_id set from query parameter
    - status = 'pending'
    """
    return create_sales_order_from_mobile(db, data, customer_id)

# ✅ Auto-detect endpoint (POS or Mobile via headers)
@router.post("/", response_model=SalesOrderOut)
def create_auto(
    data: SalesOrderCreate,
    x_source: Optional[str] = Header(None),
    x_customer_id: Optional[int] = Header(None),   # changed from x_shop_id
    db: Session = Depends(get_db)
):
    if x_source == "pos":
        return create_sales_order_from_pos(db, data)
    elif x_source == "mobile":
        if not x_customer_id:
            raise HTTPException(status_code=400, detail="x-customer-id header required for mobile orders")
        return create_sales_order_from_mobile(db, data, x_customer_id)
    else:
        raise HTTPException(status_code=400, detail="Invalid or missing x-source header. Use 'pos' or 'mobile'")

# ✅ Get all orders (filters unchanged)
@router.get("/", response_model=list[SalesOrderOut])
def read_all(
    skip: int = Query(0),
    limit: Optional[int] = Query(None),
    source: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return get_sales_orders(db, skip=skip, limit=limit, source=source, status=status)

# ✅ Get single order
@router.get("/{sales_order_id}", response_model=SalesOrderOut)
def read_one(sales_order_id: int, db: Session = Depends(get_db)):
    so = get_sales_order(db, sales_order_id)
    if not so:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return so

# ✅ Update order
@router.put("/{sales_order_id}", response_model=SalesOrderOut)
def update(sales_order_id: int, data: SalesOrderUpdate, db: Session = Depends(get_db)):
    updated = update_sales_order(db, sales_order_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return updated

# ✅ Delete order
@router.delete("/{sales_order_id}", response_model=SalesOrderOut)
def delete(sales_order_id: int, db: Session = Depends(get_db)):
    deleted = delete_sales_order(db, sales_order_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return deleted

# ✅ Update order status only
@router.patch("/{sales_order_id}/status", response_model=SalesOrderOut)
def update_status(
    sales_order_id: int,
    status: str = Query(...),
    db: Session = Depends(get_db)
):
    from services.sales_order_service import update_order_status_only
    updated = update_order_status_only(db, sales_order_id, status)
    if not updated:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return updated

# ✅ Get POS sales only
@router.get("/pos/only", response_model=list[SalesOrderOut])
def get_pos_sales_only(skip: int = Query(0), limit: Optional[int] = Query(None), db: Session = Depends(get_db)):
    return get_sales_orders(db, skip=skip, limit=limit, source="pos")

# ✅ Get Mobile orders only (shop_id IS NOT NULL)
@router.get("/mobile/only", response_model=list[SalesOrderOut])
def get_mobile_orders_only(skip: int = Query(0), limit: Optional[int] = Query(None), db: Session = Depends(get_db)):
    return get_sales_orders(db, skip=skip, limit=limit, source="mobile")