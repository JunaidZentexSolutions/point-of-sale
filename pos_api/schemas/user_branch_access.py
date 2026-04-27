from pydantic import BaseModel

class UserBranchAccessBase(BaseModel):
    user_id: int
    branch_id: int

class UserBranchAccessCreate(UserBranchAccessBase):
    pass

class UserBranchAccessOut(UserBranchAccessBase):
    class Config:
        from_attributes = True
