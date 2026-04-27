from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.user import LoginRequest, TokenResponse, UserResponse
from services.auth_service import authenticate_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# ======================
# Database Dependency
# ======================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ======================
# Login Route (AJAX Friendly)
# ======================
@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate user and return JWT access token with permissions.
    Works perfectly with AJAX requests.
    """
    result = authenticate_user(db, data.email, data.password)

    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Return full JSON with user info and permissions
    return result
