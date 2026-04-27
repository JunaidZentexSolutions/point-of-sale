from sqlalchemy.orm import Session
from models.customer_invoice import CustomerInvoice
from schemas.customer_invoice import CustomerInvoiceCreate, CustomerInvoiceUpdate
from fastapi import HTTPException

def create_customer_invoice(data: CustomerInvoiceCreate, db: Session):
    new_invoice = CustomerInvoice(**data.dict())
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    return new_invoice

def list_customer_invoices(db: Session):
    return db.query(CustomerInvoice).all()

def get_customer_invoice(invoice_id: int, db: Session):
    invoice = db.query(CustomerInvoice).filter(CustomerInvoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

def update_customer_invoice(invoice_id: int, data: CustomerInvoiceUpdate, db: Session):
    invoice = db.query(CustomerInvoice).filter(CustomerInvoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    for key, value in data.dict(exclude_unset=True).items():
        setattr(invoice, key, value)
    db.commit()
    db.refresh(invoice)
    return invoice

def delete_customer_invoice(invoice_id: int, db: Session):
    invoice = db.query(CustomerInvoice).filter(CustomerInvoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.delete(invoice)
    db.commit()
    return {"detail": "Invoice deleted successfully"}
