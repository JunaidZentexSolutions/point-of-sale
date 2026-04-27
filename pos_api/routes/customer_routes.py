from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.customer import CustomerCreate, CustomerUpdate, Customer
from typing import List
from services.customer_service import (
    create_customer,
    list_customers,
    get_customer,
    update_customer,
    delete_customer,
)

router = APIRouter(prefix="/customers", tags=["Customers"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=Customer)
def create(data: CustomerCreate, db: Session = Depends(get_db)):
    return create_customer(data, db)

@router.get("/", response_model=List[Customer])
def get_all(db: Session = Depends(get_db)):
    return list_customers(db)

@router.get("/{customer_id}", response_model=Customer)
def get_one(customer_id: int, db: Session = Depends(get_db)):
    return get_customer(customer_id, db)

@router.put("/{customer_id}", response_model=Customer)
def update(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    return update_customer(customer_id, data, db)

@router.delete("/{customer_id}")
def delete(customer_id: int, db: Session = Depends(get_db)):
    return delete_customer(customer_id, db)
