from sqlalchemy.orm import Session
from sqlalchemy import func
from models.sales_order import SalesOrder, OrderStatusEnum
from models.sales_order_item import SalesOrderItem
from models.customer import Customer
from models.user import User
from models.product import Product
from datetime import date, datetime, timedelta
from typing import List, Optional
from decimal import Decimal

def get_load_pass_aggregated(
    db: Session,
    start_date: date,
    end_date: date,
    user_ids: Optional[List[int]] = None
):
    """
    Returns aggregated product quantities for PENDING orders only.
    """
    # ✅ Fix: Convert end_date to end of day (next day 00:00:00)
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())  # 23:59:59
    
    query = db.query(
        SalesOrderItem.product_id,
        func.sum(SalesOrderItem.quantity).label('total_quantity')
    ).join(
        SalesOrder, SalesOrder.id == SalesOrderItem.sales_order_id
    ).filter(
        SalesOrder.order_date >= start_datetime,
        SalesOrder.order_date <= end_datetime,
        SalesOrder.status == OrderStatusEnum.pending
    )
    
    if user_ids:
        query = query.filter(SalesOrder.user_id.in_(user_ids))
    
    results = query.group_by(SalesOrderItem.product_id).all()
    
    products = []
    for product_id, total_qty in results:
        product = db.query(Product).filter(Product.id == product_id).first()
        products.append({
            "product_id": product_id,
            "product_name": product.name if product else f"Product {product_id}",
            "total_quantity": Decimal(str(total_qty))
        })
    
    return products

def get_product_order_details(
    db: Session,
    product_id: int,
    start_date: date,
    end_date: date,
    user_ids: Optional[List[int]] = None
):
    """
    Returns list of sales order items for a specific product (pending orders only).
    """
    # ✅ Fix: Convert end_date to end of day (23:59:59)
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())  # 23:59:59
    
    query = db.query(
        SalesOrderItem,
        SalesOrder.order_date,
        Customer.name.label('customer_name'),
        User.full_name.label('user_name')
    ).join(
        SalesOrder, SalesOrder.id == SalesOrderItem.sales_order_id
    ).outerjoin(
        Customer, Customer.id == SalesOrder.customer_id
    ).join(
        User, User.id == SalesOrder.user_id
    ).filter(
        SalesOrderItem.product_id == product_id,
        SalesOrder.order_date >= start_datetime,
        SalesOrder.order_date <= end_datetime,
        SalesOrder.status == OrderStatusEnum.pending
    )
    
    if user_ids:
        query = query.filter(SalesOrder.user_id.in_(user_ids))
    
    results = query.order_by(SalesOrder.order_date.desc()).all()
    
    order_details = []
    for item, order_date, customer_name, user_name in results:
        order_details.append({
            "sales_order_id": item.sales_order_id,
            "order_date": order_date,
            "customer_name": customer_name or "Walk-in",
            "user_name": user_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "total_price": item.total_price
        })
    
    return order_details