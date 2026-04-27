# services/supplier_ledger_service.py
from sqlalchemy.orm import Session
from models.supplier_ledger import SupplierLedger, SupplierTransactionType
from schemas.supplier_ledger import SupplierLedgerCreate, SupplierLedgerUpdate
from fastapi import HTTPException
from datetime import datetime

def create_supplier_ledger_entry(db: Session, data: SupplierLedgerCreate):
    # Calculate balance
    last_entry = db.query(SupplierLedger).filter(
        SupplierLedger.supplier_id == data.supplier_id
    ).order_by(SupplierLedger.id.desc()).first()
    
    last_balance = last_entry.balance if last_entry else 0
    new_balance = last_balance + data.debit - data.credit
    
    # Create new entry
    db_entry = SupplierLedger(
        **data.dict(),
        balance=new_balance
    )
    
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    return db_entry

def get_supplier_ledger_entries(db: Session, supplier_id: int, skip: int = 0, limit: int = 100):
    return db.query(SupplierLedger).filter(
        SupplierLedger.supplier_id == supplier_id
    ).order_by(SupplierLedger.transaction_date.desc()).offset(skip).limit(limit).all()

def get_supplier_balance(db: Session, supplier_id: int):
    last_entry = db.query(SupplierLedger).filter(
        SupplierLedger.supplier_id == supplier_id
    ).order_by(SupplierLedger.id.desc()).first()
    
    return last_entry.balance if last_entry else 0

def get_supplier_ledger_summary(db: Session, supplier_id: int):
    entries = db.query(SupplierLedger).filter(
        SupplierLedger.supplier_id == supplier_id
    ).all()
    
    total_debit = sum(float(entry.debit) for entry in entries)
    total_credit = sum(float(entry.credit) for entry in entries)
    current_balance = get_supplier_balance(db, supplier_id)
    
    return {
        "total_debit": total_debit,
        "total_credit": total_credit,
        "current_balance": current_balance,
        "total_transactions": len(entries)
    }

def update_supplier_ledger_entry(db: Session, entry_id: int, data: SupplierLedgerUpdate):
    entry = db.query(SupplierLedger).filter(SupplierLedger.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    for key, value in data.dict(exclude_unset=True).items():
        if key == "is_reconciled" and value == True:
            entry.reconciled_date = datetime.utcnow()
        setattr(entry, key, value)
    
    db.commit()
    db.refresh(entry)
    return entry

def delete_supplier_ledger_entry(db: Session, entry_id: int):
    entry = db.query(SupplierLedger).filter(SupplierLedger.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    
    supplier_id = entry.supplier_id
    db.delete(entry)
    db.commit()
    
    return {"detail": "Ledger entry deleted successfully"}