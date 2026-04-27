from sqlalchemy.orm import Session
from models.branch import Branch
from schemas.branch import BranchCreate, BranchUpdate

def create_branch(db: Session, data: BranchCreate):
    db_branch = Branch(**data.dict())
    db.add(db_branch)
    db.commit()
    db.refresh(db_branch)
    return db_branch

def get_branches(db: Session):
    return db.query(Branch).all()

def get_branch(db: Session, branch_id: int):
    return db.query(Branch).filter(Branch.id == branch_id).first()

def update_branch(db: Session, branch_id: int, data: BranchUpdate):
    db_branch = get_branch(db, branch_id)
    if not db_branch:
        return None
    for key, value in data.dict(exclude_unset=True).items():
        setattr(db_branch, key, value)
    db.commit()
    db.refresh(db_branch)
    return db_branch

def delete_branch(db: Session, branch_id: int):
    db_branch = get_branch(db, branch_id)
    if not db_branch:
        return None
    db.delete(db_branch)
    db.commit()
    return db_branch
