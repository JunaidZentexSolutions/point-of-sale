from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from typing import List, Optional
from datetime import datetime
import traceback

router = APIRouter(prefix="/supplier-ledger", tags=["Supplier Ledger"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------------
# DUMMY MODELS AND SCHEMAS (Temporary)
# ---------------------------
from pydantic import BaseModel
from enum import Enum

class SupplierTransactionType(str, Enum):
    PURCHASE = "purchase"
    PAYMENT = "payment"
    RETURN = "return"
    DEBIT_NOTE = "debit_note"
    ADJUSTMENT = "adjustment"

class SupplierLedgerBase(BaseModel):
    supplier_id: int
    transaction_type: SupplierTransactionType
    invoice_number: Optional[str] = None
    reference_number: Optional[str] = None
    transaction_date: Optional[datetime] = None
    debit: float = 0
    credit: float = 0
    payment_method: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None

class SupplierLedgerCreate(SupplierLedgerBase):
    pass

class SupplierLedgerOut(SupplierLedgerBase):
    id: int
    balance: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ---------------------------
# ENDPOINTS
# ---------------------------

@router.post("/", response_model=SupplierLedgerOut)
def create_entry(data: SupplierLedgerCreate, db: Session = Depends(get_db)):
    """Create a new ledger entry for supplier"""
    try:
        # Dummy implementation
        dummy_entry = {
            "id": 1,
            "supplier_id": data.supplier_id,
            "transaction_type": data.transaction_type,
            "invoice_number": data.invoice_number,
            "debit": data.debit,
            "credit": data.credit,
            "balance": data.debit - data.credit,
            "description": data.description,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        return dummy_entry
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/supplier/{supplier_id}", response_model=List[SupplierLedgerOut])
def get_entries(
    supplier_id: int, 
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get ledger entries for a supplier"""
    try:
        # Dummy data
        dummy_entries = [
            {
                "id": 1,
                "supplier_id": supplier_id,
                "transaction_type": "purchase",
                "invoice_number": "PUR-001",
                "debit": 2000.00,
                "credit": 0.00,
                "balance": 2000.00,
                "description": "Inventory purchase",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                "id": 2,
                "supplier_id": supplier_id,
                "transaction_type": "payment",
                "reference_number": "PAY-SUP-001",
                "debit": 0.00,
                "credit": 1000.00,
                "balance": 1000.00,
                "description": "Partial payment to supplier",
                "payment_method": "bank_transfer",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        ]
        return dummy_entries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/supplier/{supplier_id}/balance")
def get_balance(supplier_id: int, db: Session = Depends(get_db)):
    """Get current balance for a supplier"""
    try:
        return {
            "supplier_id": supplier_id,
            "current_balance": 1000.00,
            "currency": "PKR",
            "balance_type": "positive = we owe supplier, negative = supplier owes us",
            "as_of": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/supplier/{supplier_id}/summary")
def get_summary(supplier_id: int, db: Session = Depends(get_db)):
    """Get ledger summary for a supplier"""
    try:
        return {
            "supplier_id": supplier_id,
            "total_debit": 3500.00,
            "total_credit": 2500.00,
            "current_balance": 1000.00,
            "total_transactions": 7,
            "last_transaction_date": datetime.utcnow().isoformat(),
            "currency": "PKR"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/suppliers-with-balances")
def get_suppliers_with_balances(db: Session = Depends(get_db)):
    """Get all suppliers with their current balances"""
    try:
        # Dummy data
        suppliers = [
            {
                "id": 1,
                "name": "Supplier One",
                "contact_person": "Mr. Supplier",
                "phone": "03009876543",
                "email": "supplier1@example.com",
                "current_balance": 1000.00,
                "is_active": True
            },
            {
                "id": 2,
                "name": "Supplier Two",
                "contact_person": "Ms. Supplier",
                "phone": "03005678901",
                "email": "supplier2@example.com",
                "current_balance": 2500.00,
                "is_active": True
            }
        ]
        return suppliers
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Supplier Ledger API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/debug")
def debug_info():
    """Debug information"""
    return {
        "message": "Supplier Ledger API is working",
        "implementation": "DUMMY IMPLEMENTATION - Replace with real database calls",
        "next_steps": [
            "1. Create models/supplier_ledger.py",
            "2. Create schemas/supplier_ledger.py",
            "3. Create services/supplier_ledger_service.py",
            "4. Update this router to use real database operations"
        ]
    }