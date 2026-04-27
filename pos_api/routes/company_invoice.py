from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.customer_invoice import CustomerInvoiceCreate, CustomerInvoiceUpdate, CustomerInvoice
from typing import List
from services.customer_invoice_service import (
    create_customer_invoice,
    list_customer_invoices,
    get_customer_invoice,
    update_customer_invoice,
    delete_customer_invoice,
)

router = APIRouter(prefix="/customer-invoices", tags=["Customer Invoices"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=CustomerInvoice)
def create_invoice(data: CustomerInvoiceCreate, db: Session = Depends(get_db)):
    return create_customer_invoice(data, db)

@router.get("/", response_model=List[CustomerInvoice])
def get_all_invoices(db: Session = Depends(get_db)):
    return list_customer_invoices(db)

@router.get("/{invoice_id}", response_model=CustomerInvoice)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return get_customer_invoice(invoice_id, db)

@router.put("/{invoice_id}", response_model=CustomerInvoice)
def update_invoice(invoice_id: int, data: CustomerInvoiceUpdate, db: Session = Depends(get_db)):
    return update_customer_invoice(invoice_id, data, db)

@router.delete("/{invoice_id}")
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return delete_customer_invoice(invoice_id, db)
