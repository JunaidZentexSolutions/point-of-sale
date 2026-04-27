from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.role_permission import RolePermissionCreate, RolePermissionOut
from services.role_permission_service import (
    add_role_permission,
    get_role_permissions,
    get_permissions_by_role,
    delete_role_permission,
    delete_all_role_permissions  # NEW: Import this function
)

router = APIRouter(prefix="/role-permissions", tags=["Role Permissions"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=RolePermissionOut)
def assign_permission(data: RolePermissionCreate, db: Session = Depends(get_db)):
    return add_role_permission(db, data)

@router.get("/", response_model=list[RolePermissionOut])
def read_all(db: Session = Depends(get_db)):
    return get_role_permissions(db)

@router.get("/role/{role_id}", response_model=list[RolePermissionOut])
def read_by_role(role_id: int, db: Session = Depends(get_db)):
    return get_permissions_by_role(db, role_id)

# CURRENT: Delete single permission from a role
@router.delete("/single/", response_model=dict)
def unassign_single_permission(
    role_id: int = Query(..., description="Role ID"),
    permission_id: int = Query(..., description="Permission ID"),
    db: Session = Depends(get_db)
):
    rp = delete_role_permission(db, role_id, permission_id)
    if not rp:
        raise HTTPException(status_code=404, detail="Permission mapping not found")
    return {
        "message": "Permission removed from role",
        "role_id": role_id,
        "permission_id": permission_id
    }

# NEW: Delete ALL permissions for a role
@router.delete("/", response_model=dict)
def unassign_all_permissions_for_role(
    role_id: int = Query(..., description="Role ID"),
    db: Session = Depends(get_db)
):
    deleted_count = delete_all_role_permissions(db, role_id)
    return {
        "message": f"Deleted {deleted_count} permission(s) for role",
        "role_id": role_id,
        "deleted_count": deleted_count
    }

# Optional: Delete by role-permission ID
@router.delete("/{id}/", response_model=dict)
def delete_by_id(id: int, db: Session = Depends(get_db)):
    from services.role_permission_service import delete_role_permission_by_id
    rp = delete_role_permission_by_id(db, id)
    if not rp:
        raise HTTPException(status_code=404, detail="Role permission not found")
    return {
        "message": "Role permission deleted",
        "id": id,
        "role_id": rp.role_id,
        "permission_id": rp.permission_id
    }