from sqlalchemy.orm import Session
from models.user_branch_access import UserBranchAccess
from schemas.user_branch_access import UserBranchAccessCreate

def add_user_branch_access(db: Session, data: UserBranchAccessCreate):
    access = UserBranchAccess(**data.dict())
    db.add(access)
    db.commit()
    return access

def get_all_user_branch_access(db: Session):
    return db.query(UserBranchAccess).all()

def get_branches_by_user(db: Session, user_id: int):
    return db.query(UserBranchAccess).filter(UserBranchAccess.user_id == user_id).all()

def delete_user_branch_access(db: Session, user_id: int, branch_id: int):
    access = db.query(UserBranchAccess).filter_by(user_id=user_id, branch_id=branch_id).first()
    if access:
        db.delete(access)
        db.commit()
    return access
