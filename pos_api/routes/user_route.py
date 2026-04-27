from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from schemas.user import UserCreate, UserUpdate, UserOut
from services.user_service import (
    create_user, 
    get_all_users, 
    get_user, 
    update_user, 
    delete_user,
    get_user_by_email,
    activate_user,
    deactivate_user,
    count_users,
    count_active_users,
    get_users_by_role
)

router = APIRouter(prefix="/users", tags=["Users"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(data: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user
    """
    try:
        # Check if email already exists
        existing_user = get_user_by_email(db, data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        user = create_user(db, data)
        return user
        
    except ValueError as e:
        # Handle validation errors from service layer
        error_message = str(e)
        if "Email already exists" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        elif "Role with id" in error_message and "does not exist" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Validation error: {error_message}"
            )
            
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
        
    except Exception as e:
        # Handle unexpected errors
        error_detail = str(e)
        if "foreign key constraint" in error_detail.lower() or "1452" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The selected role does not exist. Please choose a valid role or leave it empty."
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {error_detail}"
        )

@router.get("/", response_model=list[UserOut])
def read_all_users(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Number of records to return"),
    active_only: bool = Query(False, description="Return only active users"),
    role_id: int = Query(None, description="Filter by role ID")
):
    """
    Get all users with optional filtering
    """
    try:
        # Get all users
        users = get_all_users(db)
        
        # Apply filters
        if active_only:
            users = [user for user in users if user.is_active]
        
        if role_id is not None:
            users = [user for user in users if user.role_id == role_id]
        
        # Apply pagination
        paginated_users = users[skip:skip + limit]
        
        return paginated_users
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching users: {str(e)}"
        )

@router.get("/{user_id}", response_model=UserOut)
def read_one_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get a specific user by ID
    """
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.put("/{user_id}", response_model=UserOut)
def update_user_endpoint(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    """
    Update an existing user
    """
    try:
        # Check if user exists
        existing_user = get_user(db, user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if email is being updated and if it already exists
        if data.email and data.email != existing_user.email:
            user_with_email = get_user_by_email(db, data.email)
            if user_with_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered to another user"
                )
        
        # Update user
        updated = update_user(db, user_id, data)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return updated
        
    except ValueError as e:
        # Handle validation errors from service layer
        error_message = str(e)
        if "Role with id" in error_message and "does not exist" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {error_message}"
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
        
    except Exception as e:
        # Handle unexpected errors
        error_detail = str(e)
        if "foreign key constraint" in error_detail.lower() or "1452" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The selected role does not exist. Please choose a valid role."
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating user: {error_detail}"
        )

@router.delete("/{user_id}", response_model=UserOut)
def delete_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    """
    Delete a user
    """
    deleted = delete_user(db, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return deleted

@router.patch("/{user_id}/activate", response_model=UserOut)
def activate_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    """
    Activate a user account
    """
    user = activate_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.patch("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    """
    Deactivate a user account
    """
    user = deactivate_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.get("/{user_id}/role", response_model=UserOut)
def get_user_with_role(user_id: int, db: Session = Depends(get_db)):
    """
    Get user with role information
    """
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # If user doesn't have role_id or role doesn't exist, include that info
    if user.role_id is None:
        user.role = None
    
    return user

@router.get("/by-role/{role_id}", response_model=list[UserOut])
def get_users_by_role_endpoint(
    role_id: int, 
    db: Session = Depends(get_db),
    active_only: bool = Query(False, description="Return only active users")
):
    """
    Get all users with a specific role
    """
    try:
        users = get_users_by_role(db, role_id)
        
        if active_only:
            users = [user for user in users if user.is_active]
        
        return users
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching users by role: {str(e)}"
        )

@router.get("/stats/summary")
def get_user_stats(db: Session = Depends(get_db)):
    """
    Get user statistics
    """
    try:
        total_users = count_users(db)
        active_users = count_active_users(db)
        inactive_users = total_users - active_users
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": inactive_users,
            "active_percentage": round((active_users / total_users * 100) if total_users > 0 else 0, 2)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching user statistics: {str(e)}"
        )

@router.get("/search/email", response_model=UserOut)
def search_user_by_email(
    email: str = Query(..., description="Email address to search for"),
    db: Session = Depends(get_db)
):
    """
    Search for a user by email address
    """
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email not found"
        )
    return user

@router.get("/search/name", response_model=list[UserOut])
def search_users_by_name(
    name: str = Query(..., description="Name to search for (partial match)"),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500)
):
    """
    Search for users by name (partial match)
    """
    try:
        # This function needs to be added to user_service.py
        from sqlalchemy import or_
        users = db.query(User).filter(
            or_(
                User.full_name.ilike(f"%{name}%"),
                User.email.ilike(f"%{name}%")
            )
        ).offset(skip).limit(limit).all()
        
        return users
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching users: {str(e)}"
        )