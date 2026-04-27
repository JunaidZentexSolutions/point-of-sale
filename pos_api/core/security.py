from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt
from typing import Dict

# -----------------------------
# JWT & Password Config
# -----------------------------
SECRET_KEY = "SUPER_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -----------------------------
# Password Hashing
# -----------------------------
def hash_password(password: str) -> str:
    """Hash a plain password"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against the hashed version"""
    return pwd_context.verify(plain_password, hashed_password)

# -----------------------------
# JWT Token Creation
# -----------------------------
def create_access_token(data: Dict) -> str:
    """
    Create a JWT access token with expiration
    `data` should contain payload like {"user_id": 1, "role_id": 2}
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
