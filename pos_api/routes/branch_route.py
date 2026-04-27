from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.branch import BranchCreate, BranchUpdate, BranchOut
from services.branch_service import (
    create_branch,
    get_branches,
    get_branch,
    update_branch,
    delete_branch
)

router = APIRouter(prefix="/branches", tags=["Branches"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=BranchOut)
def create(branch: BranchCreate, db: Session = Depends(get_db)):
    return create_branch(db, branch)

@router.get("/", response_model=list[BranchOut])
def read_all(db: Session = Depends(get_db)):
    return get_branches(db)

@router.get("/{branch_id}", response_model=BranchOut)
def read_one(branch_id: int, db: Session = Depends(get_db)):
    branch = get_branch(db, branch_id)
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    return branch

@router.put("/{branch_id}", response_model=BranchOut)
def update(branch_id: int, data: BranchUpdate, db: Session = Depends(get_db)):
    updated = update_branch(db, branch_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Branch not found")
    return updated

@router.delete("/{branch_id}", response_model=BranchOut)
def delete(branch_id: int, db: Session = Depends(get_db)):
    deleted = delete_branch(db, branch_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Branch not found")
    return deleted
