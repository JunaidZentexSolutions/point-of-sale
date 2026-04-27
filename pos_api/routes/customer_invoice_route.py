from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.invoice import InvoiceCreate, InvoiceResponse
from services import invoice_service

# ----------------------------------------
# 🧾 Invoice Routes
# ----------------------------------------
router = APIRouter(prefix="/invoices", tags=["Invoices"])


# ✅ Create Invoice
@router.post("/", response_model=InvoiceResponse)
def create_invoice(data: InvoiceCreate, db: Session = Depends(get_db)):
    invoice = invoice_service.create_invoice(db, data)
    if not invoice:
        raise HTTPException(status_code=400, detail="Failed to create invoice")
    return invoice


# ✅ Get All Invoices
@router.get("/", response_model=List[InvoiceResponse])
def get_all_invoices(db: Session = Depends(get_db)):
    invoices = invoice_service.get_invoices(db)
    return invoices


# ✅ Get Single Invoice by ID
@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = invoice_service.get_invoice(db, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


# ✅ Delete Invoice
@router.delete("/{invoice_id}")
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    deleted = invoice_service.delete_invoice(db, invoice_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return {"message": "Invoice deleted successfully"}



# -----------------------------------------------------
# 🖨️ PRINT INVOICE (HTML PAGE WITH AUTO PRINT)
# -----------------------------------------------------
@router.get("/{invoice_id}/print", response_class=HTMLResponse)
def print_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = invoice_service.get_invoice(db, invoice_id)

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    # Build invoice items HTML
    items_html = ""
    for item in invoice.items:
        items_html += f"""
        <tr>
            <td>{item.product.name}</td>
            <td>{item.quantity}</td>
            <td>{item.unit_price}</td>
            <td>{item.total_price}</td>
        </tr>
        """

    html = f"""
    <html>
    <head>
        <title>Invoice #{invoice.invoice_number}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                padding: 20px;
                background: #f5f5f5;
            }}
            .invoice-box {{
                width: 800px;
                margin: auto;
                background: #fff;
                padding: 25px;
                border-radius: 10px;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            table, th, td {{
                border: 1px solid #ccc;
                padding: 10px;
            }}
            th {{
                background: #eee;
            }}
            h2 {{
                margin-bottom: 5px;
            }}
        </style>
    </head>

    <body>
        <div class="invoice-box">
            <h2>Invoice #{invoice.invoice_number}</h2>

            <p><strong>Date:</strong> {invoice.invoice_date}</p>
            <p><strong>Customer:</strong> {invoice.customer.name}</p>

            <table>
                <tr>
                    <th>Product</th>
                    <th>Qty</th>
                    <th>Unit Price</th>
                    <th>Total</th>
                </tr>
                {items_html}
            </table>

            <h3 style="text-align:right; margin-top:20px;">
                Grand Total: {invoice.total_amount}
            </h3>
        </div>

        <script>
            window.onload = () => window.print();
        </script>
    </body>
    </html>
    """

    return HTMLResponse(html)
