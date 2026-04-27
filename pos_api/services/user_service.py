from sqlalchemy.orm import Session
from models.user import User
from models.role import Role  # ✅ Import Role model
from schemas.user import UserCreate, UserUpdate
from core.security import hash_password

# -----------------------------
# Create User with password hashing, unique email check & role validation
# -----------------------------
def create_user(db: Session, user_data: UserCreate):
    # 1. Check if email already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise ValueError("Email already exists")

    # 2. Check if role exists (if role_id is provided)
    if user_data.role_id is not None:
        role = db.query(Role).filter(Role.id == user_data.role_id).first()
        if not role:
            # Optional: You can either raise error or set role_id to None
            # Option A: Raise error (strict validation)
            # raise ValueError(f"Role with id {user_data.role_id} does not exist")
            
            # Option B: Set role_id to None (graceful handling)
            user_data.role_id = None

    # 3. Hash the password before storing
    user_dict = user_data.dict()
    user_dict['password'] = hash_password(user_data.password)

    # 4. Create new user
    new_user = User(**user_dict)
    db.add(new_user)
    
    try:
        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception as e:
        db.rollback()
        # If there's a foreign key constraint error, try with NULL role_id
        if "foreign key constraint" in str(e).lower() or "1452" in str(e):
            user_dict['role_id'] = None
            new_user = User(**user_dict)
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            return new_user
        raise

# -----------------------------
# Get All Users with role information (if needed)
# -----------------------------
def get_all_users(db: Session, include_role: bool = False):
    query = db.query(User)
    if include_role:
        query = query.join(Role, isouter=True)  # LEFT JOIN with roles table
    return query.all()

# -----------------------------
# Get Single User
# -----------------------------
def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

# -----------------------------
# Get User by Email
# -----------------------------
def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

# -----------------------------
# Update User with optional password hashing & role validation
# -----------------------------
def update_user(db: Session, user_id: int, user_data: UserUpdate):
    # 1. Find the user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None

    # 2. Prepare update data
    update_dict = user_data.dict(exclude_unset=True)
    
    # 3. Check if role exists (if role_id is being updated)
    if 'role_id' in update_dict and update_dict['role_id'] is not None:
        role = db.query(Role).filter(Role.id == update_dict['role_id']).first()
        if not role:
            # Either raise error or set to None
            # Option A: Raise error
            # raise ValueError(f"Role with id {update_dict['role_id']} does not exist")
            
            # Option B: Set to None
            update_dict['role_id'] = None
    
    # 4. Hash password if being updated
    if 'password' in update_dict and update_dict['password']:
        update_dict['password'] = hash_password(update_dict['password'])
    
    # 5. Apply updates
    for key, value in update_dict.items():
        setattr(user, key, value)

    try:
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        db.rollback()
        # Handle foreign key constraint error
        if "foreign key constraint" in str(e).lower() or "1452" in str(e):
            if 'role_id' in update_dict:
                user.role_id = None
                db.commit()
                db.refresh(user)
                return user
        raise

# -----------------------------
# Delete User
# -----------------------------
def delete_user(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user

# -----------------------------
# Additional Helper Functions
# -----------------------------
def check_role_exists(db: Session, role_id: int) -> bool:
    """Check if a role exists in the database"""
    if role_id is None:
        return True  # NULL is valid
    role = db.query(Role).filter(Role.id == role_id).first()
    return role is not None

def get_users_by_role(db: Session, role_id: int):
    """Get all users with a specific role"""
    return db.query(User).filter(User.role_id == role_id).all()

def activate_user(db: Session, user_id: int):
    """Activate a user account"""
    user = get_user(db, user_id)
    if user:
        user.is_active = True
        db.commit()
        db.refresh(user)
    return user

def deactivate_user(db: Session, user_id: int):
    """Deactivate a user account"""
    user = get_user(db, user_id)
    if user:
        user.is_active = False
        db.commit()
        db.refresh(user)
    return user

# -----------------------------
# User Count and Stats
# -----------------------------
def count_users(db: Session) -> int:
    """Get total number of users"""
    return db.query(User).count()

def count_active_users(db: Session) -> int:
    """Get number of active users"""
    return db.query(User).filter(User.is_active == True).count()

def count_users_by_role(db: Session, role_id: int) -> int:
    """Count users with a specific role"""
    return db.query(User).filter(User.role_id == role_id).count()