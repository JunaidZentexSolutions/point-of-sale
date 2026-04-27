from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
import schemas.report as report_schemas
from services.report_service import ReportService
from database import get_db

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.post("/profit-loss", response_model=report_schemas.ProfitLossReport)
def get_profit_loss_report(
    filters: report_schemas.DateRangeFilter,
    db: Session = Depends(get_db)
):
    """Generate Profit & Loss Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_profit_loss_report(filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

@router.post("/sales", response_model=report_schemas.SalesReport)
def get_sales_report(
    filters: report_schemas.DateRangeFilter,
    db: Session = Depends(get_db)
):
    """Generate Sales Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_sales_report(filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating sales report: {str(e)}")

@router.get("/stocks", response_model=report_schemas.StockReport)
def get_stock_report(db: Session = Depends(get_db)):
    """Generate Stock Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_stock_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating stock report: {str(e)}")

@router.post("/customers", response_model=report_schemas.CustomerReport)
def get_customer_report(
    filters: report_schemas.DateRangeFilter,
    db: Session = Depends(get_db)
):
    """Generate Customer Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_customer_report(filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating customer report: {str(e)}")

@router.post("/expenses", response_model=report_schemas.ExpenseReport)
def get_expense_report(
    filters: report_schemas.DateRangeFilter,
    db: Session = Depends(get_db)
):
    """Generate Expense Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_expense_report(filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating expense report: {str(e)}")

@router.post("/cash-flow", response_model=report_schemas.CashFlowReport)
def get_cash_flow_report(
    filters: report_schemas.DateRangeFilter,
    db: Session = Depends(get_db)
):
    """Generate Cash Flow Report"""
    try:
        report_service = ReportService(db)
        return report_service.generate_cash_flow_report(filters)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cash flow report: {str(e)}")

@router.get("/dashboard")
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get Dashboard Summary (Today's data)"""
    try:
        report_service = ReportService(db)
        today = date.today()
        
        today_filters = report_schemas.DateRangeFilter(
            start_date=today,
            end_date=today
        )
        
        sales_report = report_service.generate_sales_report(today_filters)
        expense_report = report_service.generate_expense_report(today_filters)
        stock_report = report_service.generate_stock_report()
        
        return {
            "today_sales": sales_report.total_sales,
            "today_orders": sales_report.total_orders,
            "today_expenses": expense_report.total_expenses,
            "low_stock_items": stock_report.low_stock_items,
            "out_of_stock_items": stock_report.out_of_stock_items
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating dashboard: {str(e)}")