from sqlalchemy.orm import Session
from models.invoice import Invoice, InvoiceItem, InvoicePayment
from schemas.invoice import InvoiceCreate
from fastapi import HTTPException
from datetime import date


# CREATE INVOICE
def create_invoice(db: Session, data: InvoiceCreate):
    try:
        invoice = Invoice(
            invoice_number=data.invoice_number,
            sales_order_id=data.sales_order_id,
            customer_id=data.customer_id,
            invoice_date=data.invoice_date,
            due_date=data.due_date,
            subtotal_amount=data.subtotal_amount,
            discount_amount=data.discount_amount,
            tax_amount=data.tax_amount,
            total_amount=data.total_amount,
            balance_due=data.total_amount,
            payment_status="unpaid",
        )

        db.add(invoice)
        db.flush()  # To get invoice.id

        for item_data in data.items:
            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=item_data.product_id,
                description=item_data.description,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                discount=item_data.discount,
                tax_rate=item_data.tax_rate,
                tax_amount=item_data.tax_amount,
                total_price=item_data.total_price,
            )
            db.add(item)

        db.commit()
        db.refresh(invoice)
        return invoice

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# GET ALL INVOICES
def get_invoices(db: Session):
    return db.query(Invoice).all()


# GET SINGLE INVOICE BY ID
def get_invoice(db: Session, invoice_id: int):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


# DELETE INVOICE
def delete_invoice(db: Session, invoice_id: int):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.delete(invoice)
    db.commit()
    return {"message": "Invoice deleted successfully"}
