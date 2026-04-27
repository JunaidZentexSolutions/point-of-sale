from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services import unit_service
from schemas.unit import UnitOut, UnitCreate, UnitUpdate
from typing import List

router = APIRouter(prefix="/units", tags=["Units"])

@router.get("/", response_model=List[UnitOut])
def get_units(db: Session = Depends(get_db)):
    return unit_service.list_units(db)

@router.post("/", response_model=UnitOut)
def create_unit(data: UnitCreate, db: Session = Depends(get_db)):
    return unit_service.create_unit(data, db)

@router.get("/{unit_id}", response_model=UnitOut)
def get_unit(unit_id: int, db: Session = Depends(get_db)):
    return unit_service.get_unit(unit_id, db)

@router.put("/{unit_id}", response_model=UnitOut)
def update_unit(unit_id: int, data: UnitUpdate, db: Session = Depends(get_db)):
    return unit_service.update_unit(unit_id, data, db)

@router.delete("/{unit_id}")
def delete_unit(unit_id: int, db: Session = Depends(get_db)):
    return unit_service.delete_unit(unit_id, db)
