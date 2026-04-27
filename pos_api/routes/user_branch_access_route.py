from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.user_branch_access import UserBranchAccessCreate, UserBranchAccessOut
from services.user_branch_access_service import (
    add_user_branch_access,
    get_all_user_branch_access,
    get_branches_by_user,
    delete_user_branch_access
)

router = APIRouter(prefix="/user-branch-access", tags=["User Branch Access"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=UserBranchAccessOut)
def add_access(data: UserBranchAccessCreate, db: Session = Depends(get_db)):
    return add_user_branch_access(db, data)

@router.get("/", response_model=list[UserBranchAccessOut])
def list_all(db: Session = Depends(get_db)):
    return get_all_user_branch_access(db)

@router.get("/user/{user_id}", response_model=list[UserBranchAccessOut])
def list_by_user(user_id: int, db: Session = Depends(get_db)):
    return get_branches_by_user(db, user_id)

@router.delete("/", response_model=UserBranchAccessOut)
def remove_access(user_id: int, branch_id: int, db: Session = Depends(get_db)):
    access = delete_user_branch_access(db, user_id, branch_id)
    if not access:
        raise HTTPException(status_code=404, detail="Access not found")
    return access
