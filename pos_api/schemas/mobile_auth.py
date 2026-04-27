from pydantic import BaseModel
from typing import Optional


# -----------------------------
# 📱 LOGIN REQUEST (Mobile App)
# -----------------------------
class MobileLoginSchema(BaseModel):
    email: str
    password: str


# -----------------------------
# 📱 LOGIN RESPONSE
# -----------------------------
class MobileUserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    message: Optional[str] = "Login successful"


# -----------------------------
# (OPTIONAL) TOKEN RESPONSE
# Future JWT use ke liye
# -----------------------------
class MobileTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: MobileUserResponse