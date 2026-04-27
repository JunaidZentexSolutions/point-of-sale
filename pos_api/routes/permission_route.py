from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.permission import PermissionCreate, PermissionUpdate, PermissionOut
from services.permission_service import (
    create_permission,
    get_permissions,
    get_permission,
    update_permission,
    delete_permission
)

router = APIRouter(prefix="/permissions", tags=["Permissions"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=PermissionOut)
def create(permission: PermissionCreate, db: Session = Depends(get_db)):
    return create_permission(db, permission)

@router.get("/", response_model=list[PermissionOut])
def read_all(db: Session = Depends(get_db)):
    return get_permissions(db)

@router.get("/{permission_id}", response_model=PermissionOut)
def read_one(permission_id: int, db: Session = Depends(get_db)):
    permission = get_permission(db, permission_id)
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")
    return permission

@router.put("/{permission_id}", response_model=PermissionOut)
def update(permission_id: int, data: PermissionUpdate, db: Session = Depends(get_db)):
    updated = update_permission(db, permission_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Permission not found")
    return updated

@router.delete("/{permission_id}", response_model=PermissionOut)
def delete(permission_id: int, db: Session = Depends(get_db)):
    deleted = delete_permission(db, permission_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Permission not found")
    return deleted
