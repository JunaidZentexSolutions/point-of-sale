from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from typing import List, Optional
from datetime import datetime
import traceback

router = APIRouter(prefix="/customer-ledger", tags=["Customer Ledger"])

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

class TransactionType(str, Enum):
    SALE = "sale"
    PAYMENT = "payment"
    REFUND = "refund"
    CREDIT_NOTE = "credit_note"
    ADJUSTMENT = "adjustment"

class CustomerLedgerBase(BaseModel):
    customer_id: int
    transaction_type: TransactionType
    invoice_number: Optional[str] = None
    reference_number: Optional[str] = None
    transaction_date: Optional[datetime] = None
    debit: float = 0
    credit: float = 0
    payment_method: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None

class CustomerLedgerCreate(CustomerLedgerBase):
    pass

class CustomerLedgerOut(CustomerLedgerBase):
    id: int
    balance: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ---------------------------
# ENDPOINTS
# ---------------------------

@router.post("/", response_model=CustomerLedgerOut)
def create_entry(data: CustomerLedgerCreate, db: Session = Depends(get_db)):
    """Create a new ledger entry"""
    try:
        # This is a dummy implementation
        # In real implementation, you would save to database
        dummy_entry = {
            "id": 1,
            "customer_id": data.customer_id,
            "transaction_type": data.transaction_type,
            "invoice_number": data.invoice_number,
            "debit": data.debit,
            "credit": data.credit,
            "balance": data.debit - data.credit,  # Simplified
            "description": data.description,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        return dummy_entry
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/customer/{customer_id}", response_model=List[CustomerLedgerOut])
def get_entries(
    customer_id: int, 
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get ledger entries for a customer"""
    try:
        # Dummy data for testing
        dummy_entries = [
            {
                "id": 1,
                "customer_id": customer_id,
                "transaction_type": "sale",
                "invoice_number": "INV-001",
                "debit": 1000.00,
                "credit": 0.00,
                "balance": 1000.00,
                "description": "Initial sale",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            {
                "id": 2,
                "customer_id": customer_id,
                "transaction_type": "payment",
                "reference_number": "PAY-001",
                "debit": 0.00,
                "credit": 500.00,
                "balance": 500.00,
                "description": "Partial payment",
                "payment_method": "cash",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        ]
        return dummy_entries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/customer/{customer_id}/balance")
def get_balance(customer_id: int, db: Session = Depends(get_db)):
    """Get current balance for a customer"""
    try:
        # Dummy balance
        return {
            "customer_id": customer_id,
            "current_balance": 500.00,
            "currency": "PKR",
            "as_of": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/customer/{customer_id}/summary")
def get_summary(customer_id: int, db: Session = Depends(get_db)):
    """Get ledger summary for a customer"""
    try:
        return {
            "customer_id": customer_id,
            "total_debit": 1500.00,
            "total_credit": 1000.00,
            "current_balance": 500.00,
            "total_transactions": 5,
            "last_transaction_date": datetime.utcnow().isoformat(),
            "currency": "PKR"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/customers-with-balances")
def get_customers_with_balances(db: Session = Depends(get_db)):
    """Get all customers with their current balances"""
    try:
        # Dummy data
        customers = [
            {
                "id": 1,
                "name": "Customer One",
                "phone": "03001234567",
                "email": "customer1@example.com",
                "current_balance": 500.00,
                "is_walkin": False
            },
            {
                "id": 2,
                "name": "Customer Two",
                "phone": "03007654321",
                "email": "customer2@example.com",
                "current_balance": 1500.00,
                "is_walkin": True
            }
        ]
        return customers
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Customer Ledger API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/debug")
def debug_info():
    """Debug information"""
    return {
        "message": "Customer Ledger API is working",
        "implementation": "DUMMY IMPLEMENTATION - Replace with real database calls",
        "next_steps": [
            "1. Create models/customer_ledger.py",
            "2. Create schemas/customer_ledger.py",
            "3. Create services/customer_ledger_service.py",
            "4. Update this router to use real database operations"
        ]
    }