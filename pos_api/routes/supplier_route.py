from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.supplier import SupplierCreate, SupplierUpdate, SupplierOut
from services.supplier_service import (
    create_supplier,
    get_suppliers,
    get_supplier,
    update_supplier,
    delete_supplier
)

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SupplierOut)
def create(supplier: SupplierCreate, db: Session = Depends(get_db)):
    return create_supplier(db, supplier)

@router.get("/", response_model=list[SupplierOut])
def read_all(db: Session = Depends(get_db)):
    return get_suppliers(db)

@router.get("/{supplier_id}", response_model=SupplierOut)
def read_one(supplier_id: int, db: Session = Depends(get_db)):
    supplier = get_supplier(db, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier

@router.put("/{supplier_id}", response_model=SupplierOut)
def update(supplier_id: int, data: SupplierUpdate, db: Session = Depends(get_db)):
    updated = update_supplier(db, supplier_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return updated

@router.delete("/{supplier_id}", response_model=SupplierOut)
def delete(supplier_id: int, db: Session = Depends(get_db)):
    deleted = delete_supplier(db, supplier_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return deleted
