from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from decimal import Decimal
from enum import Enum

class ReportPeriodEnum(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    yearly = "yearly"
    custom = "custom"

class DateRangeFilter(BaseModel):
    start_date: date
    end_date: date
    branch_id: Optional[int] = None
    period: Optional[ReportPeriodEnum] = ReportPeriodEnum.custom

class ProfitLossReport(BaseModel):
    total_revenue: Decimal
    total_cost: Decimal
    gross_profit: Decimal
    total_expenses: Decimal
    net_profit: Decimal
    date_range: str
    report_date: datetime

class SalesReport(BaseModel):
    total_sales: Decimal
    total_orders: int
    average_order_value: Decimal
    date_range: str
    daily_sales: List[Dict[str, Any]]

class StockReport(BaseModel):
    total_products: int
    total_stock_value: Decimal
    low_stock_items: int
    out_of_stock_items: int
    low_stock_products: List[Dict[str, Any]]

class CustomerReport(BaseModel):
    total_customers: int
    new_customers: int
    top_customers: List[Dict[str, Any]]
    customer_retention_rate: Decimal

class ExpenseReport(BaseModel):
    total_expenses: Decimal
    expenses_by_category: List[Dict[str, Any]]
    date_range: str

class CashFlowReport(BaseModel):
    cash_in: Decimal
    cash_out: Decimal
    net_cash_flow: Decimal
    opening_balance: Decimal
    closing_balance: Decimal
    date_range: str