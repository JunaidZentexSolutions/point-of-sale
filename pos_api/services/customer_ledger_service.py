# services/customer_ledger_service.py
from sqlalchemy.orm import Session
from models.customer_ledger import CustomerLedger, TransactionType
from schemas.customer_ledger import CustomerLedgerCreate, CustomerLedgerUpdate
from fastapi import HTTPException
from datetime import datetime

def create_customer_ledger_entry(db: Session, data: CustomerLedgerCreate):
    # Calculate balance
    last_entry = db.query(CustomerLedger).filter(
        CustomerLedger.customer_id == data.customer_id
    ).order_by(CustomerLedger.id.desc()).first()
    
    last_balance = last_entry.balance if last_entry else 0
    new_balance = last_balance + data.debit - data.credit
    
    # Create new entry
    db_entry = CustomerLedger(
        **data.dict(),
        balance=new_balance
    )
    
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Update customer's current balance if needed
    # (You might want to add a current_balance field in Customer model)
    
    return db_entry

def get_customer_ledger_entries(db: Session, customer_id: int, skip: int = 0, limit: int = 100):
    return db.query(CustomerLedger).filter(
        CustomerLedger.customer_id == customer_id
    ).order_by(CustomerLedger.transaction_date.desc()).offset(skip).limit(limit).all()

def get_customer_balance(db: Session, customer_id: int):
    last_entry = db.query(CustomerLedger).filter(
        CustomerLedger.customer_id == customer_id
    ).order_by(CustomerLedger.id.desc()).first()
    
    return last_entry.balance if last_entry else 0

def get_customer_ledger_summary(db: Session, customer_id: int):
    entries = db.query(CustomerLedger).filter(
        CustomerLedger.customer_id == customer_id
    ).all()
    
    total_debit = sum(float(entry.debit) for entry in entries)
    total_credit = sum(float(entry.credit) for entry in entries)
    current_balance = get_customer_balance(db, customer_id)
    
    return {
        "total_debit": total_debit,
        "total_credit": total_credit,
        "current_balance": current_balance,
        "total_transactions": len(entries)
    }

def update_customer_ledger_entry(db: Session, entry_id: int, data: CustomerLedgerUpdate):
    entry = db.query(CustomerLedger).filter(CustomerLedger.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    for key, value in data.dict(exclude_unset=True).items():
        if key == "is_reconciled" and value == True:
            entry.reconciled_date = datetime.utcnow()
        setattr(entry, key, value)
    
    db.commit()
    db.refresh(entry)
    return entry

def delete_customer_ledger_entry(db: Session, entry_id: int):
    entry = db.query(CustomerLedger).filter(CustomerLedger.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    # Recalculate balances for subsequent entries
    customer_id = entry.customer_id
    db.delete(entry)
    db.commit()
    
    # Recalculate balances (you might want to implement this)
    # recalculate_customer_balances(db, customer_id)
    
    return {"detail": "Ledger entry deleted successfully"}