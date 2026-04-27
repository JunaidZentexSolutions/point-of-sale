from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, or_
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import List, Dict, Any, Optional
import models
import schemas.report as report_schemas

class ReportService:
    
    def __init__(self, db: Session):
        self.db = db

    def _ensure_datetime(self, date_val, end_of_day=False):
        """
        Convert date to datetime with proper time handling
        Handle both string and date objects safely
        """
        try:
            if isinstance(date_val, str):
                # Parse string date (YYYY-MM-DD)
                dt = datetime.strptime(date_val, '%Y-%m-%d')
            elif isinstance(date_val, date):
                # Convert date to datetime
                dt = datetime.combine(date_val, datetime.min.time())
            elif isinstance(date_val, datetime):
                dt = date_val
            else:
                raise ValueError(f"Invalid date type: {type(date_val)}")
            
            if end_of_day:
                # End of day: 23:59:59.999999
                dt = dt.replace(hour=23, minute=59, second=59, microsecond=999999)
            else:
                # Start of day: 00:00:00.000000
                dt = dt.replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Remove any timezone info if present
            if dt.tzinfo is not None:
                dt = dt.replace(tzinfo=None)
            
            return dt
        except Exception as e:
            print(f"Error in _ensure_datetime: {e}, value: {date_val}")
            raise

    def generate_sales_report(self, filters: report_schemas.DateRangeFilter) -> report_schemas.SalesReport:
        """Generate Sales Report"""
        try:
            # Convert dates to datetime for proper comparison
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Total Sales and Orders
            sales_data = self.db.query(
                func.count(models.SalesOrder.id).label('total_orders'),
                func.sum(models.SalesOrder.grand_total).label('total_sales')
            ).filter(
                and_(
                    models.SalesOrder.order_date >= start_date,
                    models.SalesOrder.order_date <= end_date
                )
            )
            
            if filters.branch_id:
                sales_data = sales_data.filter(models.SalesOrder.branch_id == filters.branch_id)
            
            result = sales_data.first()
            total_orders = result.total_orders or 0
            total_sales = result.total_sales or Decimal('0.00')
            avg_order_value = total_sales / total_orders if total_orders > 0 else Decimal('0.00')

            # Daily Sales Breakdown
            daily_sales = self.db.query(
                func.date(models.SalesOrder.order_date).label('sale_date'),
                func.count(models.SalesOrder.id).label('orders'),
                func.sum(models.SalesOrder.grand_total).label('sales')
            ).filter(
                and_(
                    models.SalesOrder.order_date >= start_date,
                    models.SalesOrder.order_date <= end_date
                )
            )
            
            if filters.branch_id:
                daily_sales = daily_sales.filter(models.SalesOrder.branch_id == filters.branch_id)
            
            daily_sales = daily_sales.group_by(func.date(models.SalesOrder.order_date)).all()

            daily_data = [
                {
                    'date': row.sale_date.strftime('%Y-%m-%d'),
                    'orders': row.orders,
                    'sales': float(row.sales) if row.sales else 0.0
                }
                for row in daily_sales
            ]

            return report_schemas.SalesReport(
                total_sales=total_sales,
                total_orders=total_orders,
                average_order_value=avg_order_value,
                date_range=f"{filters.start_date} to {filters.end_date}",
                daily_sales=daily_data
            )
        except Exception as e:
            print(f"Error in generate_sales_report: {e}")
            raise

    def generate_profit_loss_report(self, filters: report_schemas.DateRangeFilter) -> report_schemas.ProfitLossReport:
        """Generate Profit & Loss Report"""
        try:
            # Convert dates to datetime for proper comparison
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Total Revenue from Sales
            sales_query = self.db.query(func.sum(models.SalesOrder.grand_total)).filter(
                and_(
                    models.SalesOrder.order_date >= start_date,
                    models.SalesOrder.order_date <= end_date
                )
            )
            if filters.branch_id:
                sales_query = sales_query.filter(models.SalesOrder.branch_id == filters.branch_id)
            total_revenue = sales_query.scalar() or Decimal('0.00')

            # Total Cost (Purchase Cost)
            purchase_query = self.db.query(func.sum(models.PurchaseOrder.total_amount)).filter(
                and_(
                    models.PurchaseOrder.purchase_date >= start_date,
                    models.PurchaseOrder.purchase_date <= end_date
                )
            )
            if filters.branch_id:
                purchase_query = purchase_query.filter(models.PurchaseOrder.branch_id == filters.branch_id)
            total_cost = purchase_query.scalar() or Decimal('0.00')

            # Total Expenses
            expense_query = self.db.query(func.sum(models.Expense.amount)).filter(
                and_(
                    models.Expense.expense_date >= start_date,
                    models.Expense.expense_date <= end_date
                )
            )
            if filters.branch_id:
                expense_query = expense_query.filter(models.Expense.branch_id == filters.branch_id)
            total_expenses = expense_query.scalar() or Decimal('0.00')

            # Calculations
            gross_profit = total_revenue - total_cost
            net_profit = gross_profit - total_expenses

            return report_schemas.ProfitLossReport(
                total_revenue=total_revenue,
                total_cost=total_cost,
                gross_profit=gross_profit,
                total_expenses=total_expenses,
                net_profit=net_profit,
                date_range=f"{filters.start_date} to {filters.end_date}",
                report_date=datetime.now()
            )
        except Exception as e:
            print(f"Error in generate_profit_loss_report: {e}")
            raise

    def generate_stock_report(self, filters: Optional[report_schemas.DateRangeFilter] = None) -> report_schemas.StockReport:
        """Generate Stock Report"""
        try:
            # Total Products and Stock Value
            products_query = self.db.query(models.Product).filter(models.Product.is_active == True)
            
            if filters and filters.branch_id:
                products_query = products_query.filter(models.Product.branch_id == filters.branch_id)
            
            products = products_query.all()
            
            total_products = len(products)
            total_stock_value = sum(
                product.stock_quantity * product.purchase_price 
                for product in products
            )
            
            # Low Stock Items
            low_stock_items = [
                product for product in products 
                if product.stock_quantity <= product.low_stock_threshold
            ]
            
            out_of_stock_items = [product for product in products if product.stock_quantity == 0]
            
            low_stock_products = [
                {
                    'id': product.id,
                    'name': product.name,
                    'current_stock': product.stock_quantity,
                    'low_stock_threshold': product.low_stock_threshold
                }
                for product in low_stock_items
            ]

            return report_schemas.StockReport(
                total_products=total_products,
                total_stock_value=total_stock_value,
                low_stock_items=len(low_stock_items),
                out_of_stock_items=len(out_of_stock_items),
                low_stock_products=low_stock_products
            )
        except Exception as e:
            print(f"Error in generate_stock_report: {e}")
            raise

    def generate_customer_report(self, filters: report_schemas.DateRangeFilter) -> report_schemas.CustomerReport:
        """Generate Customer Report"""
        try:
            # Convert dates to datetime for proper comparison
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Total Customers
            total_customers = self.db.query(func.count(models.Customer.id)).scalar() or 0
            
            # New Customers in period - using created_at field
            new_customers = self.db.query(func.count(models.Customer.id)).filter(
                and_(
                    models.Customer.created_at >= start_date,
                    models.Customer.created_at <= end_date
                )
            ).scalar() or 0

            # Top Customers by Sales
            top_customers_query = self.db.query(
                models.Customer.name,
                func.sum(models.SalesOrder.grand_total).label('total_spent'),
                func.count(models.SalesOrder.id).label('total_orders')
            ).join(
                models.SalesOrder, models.SalesOrder.customer_id == models.Customer.id
            ).filter(
                and_(
                    models.SalesOrder.order_date >= start_date,
                    models.SalesOrder.order_date <= end_date
                )
            )
            
            if filters.branch_id:
                top_customers_query = top_customers_query.filter(
                    models.SalesOrder.branch_id == filters.branch_id
                )
            
            top_customers_query = top_customers_query.group_by(models.Customer.id).order_by(desc('total_spent')).limit(10)

            top_customers = [
                {
                    'name': row.name,
                    'total_spent': float(row.total_spent) if row.total_spent else 0.0,
                    'total_orders': row.total_orders
                }
                for row in top_customers_query
            ]

            return report_schemas.CustomerReport(
                total_customers=total_customers,
                new_customers=new_customers,
                top_customers=top_customers,
                customer_retention_rate=Decimal('0.00')
            )
        except Exception as e:
            print(f"Error in generate_customer_report: {e}")
            raise

    def generate_expense_report(self, filters: report_schemas.DateRangeFilter) -> report_schemas.ExpenseReport:
        """Generate Expense Report"""
        try:
            # Convert dates to datetime for proper comparison
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Total Expenses
            total_expenses_query = self.db.query(func.sum(models.Expense.amount)).filter(
                and_(
                    models.Expense.expense_date >= start_date,
                    models.Expense.expense_date <= end_date
                )
            )
            if filters.branch_id:
                total_expenses_query = total_expenses_query.filter(models.Expense.branch_id == filters.branch_id)
            total_expenses = total_expenses_query.scalar() or Decimal('0.00')

            # Expenses by Category
            expenses_by_category = self.db.query(
                models.ExpenseCategory.name,
                func.sum(models.Expense.amount).label('total_amount')
            ).join(
                models.Expense, models.Expense.expense_category_id == models.ExpenseCategory.id
            ).filter(
                and_(
                    models.Expense.expense_date >= start_date,
                    models.Expense.expense_date <= end_date
                )
            )
            
            if filters.branch_id:
                expenses_by_category = expenses_by_category.filter(models.Expense.branch_id == filters.branch_id)
            
            expenses_by_category = expenses_by_category.group_by(models.ExpenseCategory.name).all()

            category_data = [
                {
                    'category': row.name,
                    'amount': float(row.total_amount) if row.total_amount else 0.0
                }
                for row in expenses_by_category
            ]

            return report_schemas.ExpenseReport(
                total_expenses=total_expenses,
                expenses_by_category=category_data,
                date_range=f"{filters.start_date} to {filters.end_date}"
            )
        except Exception as e:
            print(f"Error in generate_expense_report: {e}")
            raise

    def generate_cash_flow_report(self, filters: report_schemas.DateRangeFilter) -> report_schemas.CashFlowReport:
        """Generate Cash Flow Report"""
        try:
            # Convert dates to datetime for proper comparison
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Cash In (Sales Payments)
            cash_in_query = self.db.query(func.sum(models.SalesPayment.amount)).filter(
                and_(
                    models.SalesPayment.payment_date >= start_date,
                    models.SalesPayment.payment_date <= end_date
                )
            )
            cash_in = cash_in_query.scalar() or Decimal('0.00')

            # Cash Out (Expenses + Purchase Payments)
            expenses_out = self.db.query(func.sum(models.Expense.amount)).filter(
                and_(
                    models.Expense.expense_date >= start_date,
                    models.Expense.expense_date <= end_date
                )
            ).scalar() or Decimal('0.00')

            purchase_payments_out = self.db.query(func.sum(models.PurchasePayment.amount_paid)).filter(
                and_(
                    models.PurchasePayment.payment_date >= start_date,
                    models.PurchasePayment.payment_date <= end_date
                )
            ).scalar() or Decimal('0.00')

            cash_out = expenses_out + purchase_payments_out
            net_cash_flow = cash_in - cash_out

            return report_schemas.CashFlowReport(
                cash_in=cash_in,
                cash_out=cash_out,
                net_cash_flow=net_cash_flow,
                opening_balance=Decimal('0.00'),
                closing_balance=net_cash_flow,
                date_range=f"{filters.start_date} to {filters.end_date}"
            )
        except Exception as e:
            print(f"Error in generate_cash_flow_report: {e}")
            raise

    def generate_product_analysis_report(self, filters: report_schemas.DateRangeFilter) -> List[Dict[str, Any]]:
        """Generate detailed product analysis report"""
        try:
            start_date = self._ensure_datetime(filters.start_date, end_of_day=False)
            end_date = self._ensure_datetime(filters.end_date, end_of_day=True)
            
            # Get product sales with quantities and amounts
            product_sales = self.db.query(
                models.Product.id,
                models.Product.name,
                func.sum(models.SalesOrderItem.quantity).label('quantity_sold'),
                func.sum(models.SalesOrderItem.quantity * models.SalesOrderItem.unit_price).label('total_revenue')
            ).join(
                models.SalesOrderItem, models.SalesOrderItem.product_id == models.Product.id
            ).join(
                models.SalesOrder, models.SalesOrder.id == models.SalesOrderItem.sales_order_id
            ).filter(
                and_(
                    models.SalesOrder.order_date >= start_date,
                    models.SalesOrder.order_date <= end_date
                )
            )
            
            if filters.branch_id:
                product_sales = product_sales.filter(models.SalesOrder.branch_id == filters.branch_id)
            
            product_sales = product_sales.group_by(models.Product.id, models.Product.name).all()
            
            results = []
            for row in product_sales:
                # Get product cost from product table
                product = self.db.query(models.Product).filter(models.Product.id == row.id).first()
                if product:
                    total_cost = row.quantity_sold * product.purchase_price if row.quantity_sold else Decimal('0.00')
                    total_profit = row.total_revenue - total_cost if row.total_revenue else Decimal('0.00')
                    profit_margin = (total_profit / row.total_revenue * 100) if row.total_revenue and row.total_revenue > 0 else Decimal('0.00')
                    
                    results.append({
                        'product_id': row.id,
                        'product_name': row.name,
                        'quantity_sold': row.quantity_sold or 0,
                        'total_revenue': float(row.total_revenue) if row.total_revenue else 0.0,
                        'total_cost': float(total_cost) if total_cost else 0.0,
                        'total_profit': float(total_profit) if total_profit else 0.0,
                        'profit_margin': float(profit_margin) if profit_margin else 0.0
                    })
            
            return results
        except Exception as e:
            print(f"Error in generate_product_analysis_report: {e}")
            raise

    def get_dashboard_summary(self, branch_id: Optional[int] = None) -> Dict[str, Any]:
        """Get Dashboard Summary for today"""
        try:
            today = date.today()
            
            # Today's date range (start to end)
            start_date = self._ensure_datetime(today, end_of_day=False)
            end_date = self._ensure_datetime(today, end_of_day=True)
            
            # Create filters
            filters = report_schemas.DateRangeFilter(
                start_date=today,
                end_date=today,
                branch_id=branch_id
            )
            
            # Get today's sales
            sales_report = self.generate_sales_report(filters)
            
            # Get today's expenses
            expense_report = self.generate_expense_report(filters)
            
            # Get stock report (no date filter needed)
            stock_report = self.generate_stock_report(
                report_schemas.DateRangeFilter(
                    start_date=today,
                    end_date=today,
                    branch_id=branch_id
                ) if branch_id else None
            )
            
            return {
                "today_sales": sales_report.total_sales,
                "today_orders": sales_report.total_orders,
                "today_expenses": expense_report.total_expenses,
                "low_stock_items": stock_report.low_stock_items,
                "out_of_stock_items": stock_report.out_of_stock_items,
                "report_date": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error in get_dashboard_summary: {e}")
            raise