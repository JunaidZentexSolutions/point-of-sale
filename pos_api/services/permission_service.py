from sqlalchemy.orm import Session
from models.permission import Permission
from schemas.permission import PermissionCreate, PermissionUpdate

def create_permission(db: Session, data: PermissionCreate):
    db_permission = Permission(**data.dict())
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission

def get_permissions(db: Session):
    return db.query(Permission).all()

def get_permission(db: Session, permission_id: int):
    return db.query(Permission).filter(Permission.id == permission_id).first()

def update_permission(db: Session, permission_id: int, data: PermissionUpdate):
    db_permission = get_permission(db, permission_id)
    if not db_permission:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(db_permission, key, value)
    db.commit()
    db.refresh(db_permission)
    return db_permission

def delete_permission(db: Session, permission_id: int):
    db_permission = get_permission(db, permission_id)
    if not db_permission:
        return None
    db.delete(db_permission)
    db.commit()
    return db_permission
