from sqlalchemy.orm import Session
from models.user import User
from core.security import verify_password, create_access_token

def authenticate_user(db: Session, email: str, password: str):
    """
    Authenticate a user by email and password.
    Returns a dict with JWT token, token_type, and user info including permissions.
    """

    # 🔹 Fetch user
    user = db.query(User).filter(User.email == email).first()

    # 🔹 Check user exists and password is correct
    if not user or not verify_password(password, user.password):
        return None

    # 🔹 Check if user is active
    if not user.is_active:
        return None

    # 🔹 Fetch permissions from role (if assigned)
    permissions = []
    if user.role:
        # Unique permission names
        permissions = list({perm.name for perm in user.role.permissions})

    # 🔹 Create JWT token
    payload = {
        "user_id": user.id,
        "role_id": user.role_id
    }
    token = create_access_token(payload)

    # 🔹 Return structured response for frontend
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "role_id": user.role_id,
            "permissions": permissions
        }
    }
