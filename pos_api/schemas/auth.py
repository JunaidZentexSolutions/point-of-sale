from pydantic import BaseModel
from typing import List

# ======================
# Request Schema
# ======================
class LoginRequest(BaseModel):
    email: str
    password: str

# ======================
# User Info in Response
# ======================
class UserResponse(BaseModel):
    id: int
    role_id: int
    permissions: List[str]

# ======================
# Token + User Response
# ======================
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
