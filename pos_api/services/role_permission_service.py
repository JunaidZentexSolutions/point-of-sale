from sqlalchemy.orm import Session
from models.role_permission import RolePermission
from schemas.role_permission import RolePermissionCreate

def add_role_permission(db: Session, data: RolePermissionCreate):
    db_rp = RolePermission(**data.dict())
    db.add(db_rp)
    db.commit()
    db.refresh(db_rp)
    return db_rp

def get_role_permissions(db: Session):
    return db.query(RolePermission).all()

def get_permissions_by_role(db: Session, role_id: int):
    return db.query(RolePermission).filter(RolePermission.role_id == role_id).all()

# NEW: Delete all permissions for a specific role
def delete_all_role_permissions(db: Session, role_id: int):
    """Delete all permissions for a specific role"""
    rps = db.query(RolePermission).filter(RolePermission.role_id == role_id).all()
    if rps:
        for rp in rps:
            db.delete(rp)
        db.commit()
    return len(rps)  # Return number of permissions deleted

# Keep existing function for single permission deletion
def delete_role_permission(db: Session, role_id: int, permission_id: int):
    """Delete a specific permission from a role"""
    rp = db.query(RolePermission).filter(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    ).first()
    if rp:
        db.delete(rp)
        db.commit()
    return rp

# NEW: Delete single role-permission by ID
def delete_role_permission_by_id(db: Session, id: int):
    """Delete role-permission by its ID"""
    rp = db.query(RolePermission).filter(RolePermission.id == id).first()
    if rp:
        db.delete(rp)
        db.commit()
    return rp