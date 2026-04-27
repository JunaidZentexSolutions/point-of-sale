from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user import User
from models.role import Role
from utils.hash import verify_password


ALLOWED_ROLE = "OrderTaker"


def mobile_login(email: str, password: str, db: Session):

    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not verify_password(password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    role = db.query(Role).filter(Role.id == user.role_id).first()

    if not role:
        raise HTTPException(
            status_code=403,
            detail="Role not found"
        )

    # 🔥 ONLY ORDER TAKER CAN LOGIN
    if role.name != ALLOWED_ROLE:
        raise HTTPException(
            status_code=403,
            detail="Access denied. Only Order Taker app users allowed."
        )

    return {
        "message": "Mobile login successful",
        "user_id": user.id,
        "name": user.full_name,
        "role": role.name
    }