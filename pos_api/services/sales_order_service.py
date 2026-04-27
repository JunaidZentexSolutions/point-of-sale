from sqlalchemy.orm import Session, joinedload
from models.sales_order import SalesOrder, OrderStatusEnum, PaymentStatusEnum
from schemas.sales_order import SalesOrderCreate, SalesOrderUpdate
from services.sales_order_item_service import update_sales_order_item
from typing import List, Optional
from fastapi import HTTPException

# ==================== CREATE FUNCTIONS ====================

def create_sales_order_from_pos(db: Session, data: SalesOrderCreate):
    """
    Create a new sales order from POS
    - shop_id = NULL
    - status = 'completed'
    """
    order_data = data.model_dump()
    order_data['shop_id'] = None
    order_data['status'] = OrderStatusEnum.completed
    sales_order = SalesOrder(**order_data)
    db.add(sales_order)
    db.commit()
    db.refresh(sales_order)
    return sales_order

def create_sales_order_from_mobile(db: Session, data: SalesOrderCreate, customer_id: int):
    """
    Create a new order from Mobile App
    - shop_id = NULL
    - customer_id = provided value
    - status = 'pending'
    """
    order_data = data.model_dump()
    order_data['shop_id'] = None
    order_data['customer_id'] = customer_id
    order_data['status'] = OrderStatusEnum.pending
    sales_order = SalesOrder(**order_data)
    db.add(sales_order)
    db.commit()
    db.refresh(sales_order)
    return sales_order

def create_sales_order(db: Session, data: SalesOrderCreate, source: str = "pos", customer_id: Optional[int] = None):
    """
    Generic create function with source detection
    source: 'pos' or 'mobile'
    """
    if source == "mobile":
        if not customer_id:
            raise HTTPException(status_code=400, detail="customer_id required for mobile orders")
        return create_sales_order_from_mobile(db, data, customer_id)
    else:
        return create_sales_order_from_pos(db, data)

# ==================== READ FUNCTIONS ====================

def get_sales_orders(
    db: Session, 
    skip: int = 0, 
    limit: Optional[int] = None, 
    user_id: Optional[int] = None,
    source: Optional[str] = None,
    status: Optional[str] = None,
    shop_id: Optional[int] = None
):
    query = db.query(SalesOrder).options(joinedload(SalesOrder.items))
    if user_id:
        query = query.filter(SalesOrder.user_id == user_id)
    if source == "pos":
        query = query.filter(SalesOrder.shop_id == None)
    elif source == "mobile":
        query = query.filter(SalesOrder.shop_id != None)
    if status:
        query = query.filter(SalesOrder.status == status)
    if shop_id:
        query = query.filter(SalesOrder.shop_id == shop_id)
    query = query.order_by(SalesOrder.id.desc())
    if limit is not None:
        query = query.offset(skip).limit(limit)
    else:
        if skip > 0:
            query = query.offset(skip)
    return query.all()

def get_sales_order(db: Session, sales_order_id: int):
    return db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.id == sales_order_id).first()

def get_sales_orders_by_user(db: Session, user_id: int, skip: int = 0, limit: Optional[int] = None):
    query = db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.user_id == user_id).order_by(SalesOrder.id.desc())
    if limit is not None:
        query = query.offset(skip).limit(limit)
    elif skip > 0:
        query = query.offset(skip)
    return query.all()

def get_pos_sales_only(db: Session, skip: int = 0, limit: Optional[int] = None):
    query = db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.shop_id == None).order_by(SalesOrder.id.desc())
    if limit is not None:
        query = query.offset(skip).limit(limit)
    elif skip > 0:
        query = query.offset(skip)
    return query.all()

def get_mobile_orders_only(db: Session, skip: int = 0, limit: Optional[int] = None):
    query = db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.shop_id != None).order_by(SalesOrder.id.desc())
    if limit is not None:
        query = query.offset(skip).limit(limit)
    elif skip > 0:
        query = query.offset(skip)
    return query.all()

def get_orders_by_shop(db: Session, shop_id: int, skip: int = 0, limit: Optional[int] = None):
    query = db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.shop_id == shop_id).order_by(SalesOrder.id.desc())
    if limit is not None:
        query = query.offset(skip).limit(limit)
    elif skip > 0:
        query = query.offset(skip)
    return query.all()

# ==================== UPDATE FUNCTIONS ====================

def update_sales_order(db: Session, sales_order_id: int, data: SalesOrderUpdate):
    sales_order = db.query(SalesOrder).options(joinedload(SalesOrder.items)).filter(SalesOrder.id == sales_order_id).first()
    if not sales_order:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        if key != "items":
            setattr(sales_order, key, value)
    if "items" in data.model_dump(exclude_unset=True):
        for item_data in data.items:
            update_sales_order_item(db, item_data.id, item_data)
    db.commit()
    db.refresh(sales_order)
    return sales_order

def update_order_status(db: Session, sales_order_id: int, new_status: str):
    sales_order = db.query(SalesOrder).filter(SalesOrder.id == sales_order_id).first()
    if not sales_order:
        return None
    try:
        status_enum = OrderStatusEnum(new_status)
        sales_order.status = status_enum
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {[s.value for s in OrderStatusEnum]}")
    db.commit()
    db.refresh(sales_order)
    return sales_order

def update_shop_id(db: Session, sales_order_id: int, shop_id: Optional[int]):
    sales_order = db.query(SalesOrder).filter(SalesOrder.id == sales_order_id).first()
    if not sales_order:
        return None
    sales_order.shop_id = shop_id
    db.commit()
    db.refresh(sales_order)
    return sales_order

# ==================== DELETE FUNCTIONS ====================

def delete_sales_order(db: Session, sales_order_id: int):
    sales_order = db.query(SalesOrder).filter(SalesOrder.id == sales_order_id).first()
    if not sales_order:
        return None
    db.delete(sales_order)
    db.commit()
    return sales_order

# ==================== STATS & SUMMARY FUNCTIONS ====================

def get_sales_order_stats_by_user(db: Session, user_id: int):
    from sqlalchemy import func
    stats = db.query(
        func.count(SalesOrder.id).label('total_orders'),
        func.sum(SalesOrder.grand_total).label('total_sales'),
        func.avg(SalesOrder.grand_total).label('avg_order_value'),
        func.max(SalesOrder.grand_total).label('max_order_value'),
        func.min(SalesOrder.grand_total).label('min_order_value')
    ).filter(SalesOrder.user_id == user_id).first()
    return {
        "total_orders": stats.total_orders or 0,
        "total_sales": float(stats.total_sales or 0),
        "avg_order_value": float(stats.avg_order_value or 0),
        "max_order_value": float(stats.max_order_value or 0),
        "min_order_value": float(stats.min_order_value or 0)
    }

def get_sales_order_summary(db: Session, user_id: Optional[int] = None, source: Optional[str] = None):
    from sqlalchemy import func
    query = db.query(
        SalesOrder.payment_status,
        func.count(SalesOrder.id).label('count'),
        func.sum(SalesOrder.grand_total).label('total_amount')
    )
    if user_id:
        query = query.filter(SalesOrder.user_id == user_id)
    if source == "pos":
        query = query.filter(SalesOrder.shop_id == None)
    elif source == "mobile":
        query = query.filter(SalesOrder.shop_id != None)
    results = query.group_by(SalesOrder.payment_status).all()
    summary = {
        "pending": {"count": 0, "total_amount": 0.0},
        "partial": {"count": 0, "total_amount": 0.0},
        "paid": {"count": 0, "total_amount": 0.0}
    }
    for result in results:
        status = result.payment_status.value if hasattr(result.payment_status, 'value') else result.payment_status
        summary[status] = {
            "count": result.count,
            "total_amount": float(result.total_amount or 0)
        }
    return summary

def get_order_status_summary(db: Session, user_id: Optional[int] = None):
    from sqlalchemy import func
    query = db.query(
        SalesOrder.status,
        func.count(SalesOrder.id).label('count'),
        func.sum(SalesOrder.grand_total).label('total_amount')
    )
    if user_id:
        query = query.filter(SalesOrder.user_id == user_id)
    results = query.group_by(SalesOrder.status).all()
    summary = {}
    for result in results:
        status = result.status.value if hasattr(result.status, 'value') else result.status
        summary[status] = {
            "count": result.count,
            "total_amount": float(result.total_amount or 0)
        }
    return summary

def get_dashboard_stats(db: Session, user_id: Optional[int] = None):
    from sqlalchemy import func
    query = db.query(SalesOrder)
    if user_id:
        query = query.filter(SalesOrder.user_id == user_id)
    total_orders = query.count()
    total_revenue = db.query(func.sum(SalesOrder.grand_total)).filter(SalesOrder.user_id == user_id if user_id else True).scalar() or 0
    pos_orders = query.filter(SalesOrder.shop_id == None).count()
    mobile_orders = query.filter(SalesOrder.shop_id != None).count()
    pos_revenue = db.query(func.sum(SalesOrder.grand_total)).filter(
        SalesOrder.shop_id == None,
        SalesOrder.user_id == user_id if user_id else True
    ).scalar() or 0
    mobile_revenue = db.query(func.sum(SalesOrder.grand_total)).filter(
        SalesOrder.shop_id != None,
        SalesOrder.user_id == user_id if user_id else True
    ).scalar() or 0
    pending_orders = query.filter(SalesOrder.status == OrderStatusEnum.pending).count()
    completed_orders = query.filter(SalesOrder.status == OrderStatusEnum.completed).count()
    return {
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "pos": {"orders": pos_orders, "revenue": float(pos_revenue)},
        "mobile": {"orders": mobile_orders, "revenue": float(mobile_revenue)},
        "status_breakdown": {"pending": pending_orders, "completed": completed_orders}
    }