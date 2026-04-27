from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas.auth import LoginSchema
from services.mobile_auth_service import mobile_login


router = APIRouter(
    prefix="/mobile/auth",
    tags=["Mobile Auth"]
)


@router.post("/login")
def login(data: LoginSchema, db: Session = Depends(get_db)):
    return mobile_login(data.email, data.password, db)