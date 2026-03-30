from fastapi import Depends, HTTPException,status
from fastapi.security import HTTPBearer
from starlette.requests import Request
from app.core.security import decode_token
from app.core.database import get_db
from app.utils.user_service import UserService
from typing import Optional

security = HTTPBearer()


async def get_current_user(
    credentials = Depends(security),
    db = Depends(get_db)
):
    """
    Dependency to get current authenticated user from JWT token
    """
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email = payload.get("sub")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    
    user_service = UserService(db)
    user = await user_service.get_user_by_email(email)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    return user


async def get_current_admin(current_user = Depends(get_current_user)):
    """
    Dependency to ensure user is admin
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can access this resource",
        )
    return current_user


async def get_optional_user(
    credentials: Optional = Depends(security),
    db = Depends(get_db)
):
    """
    Dependency to optionally get current user (not required)
    """
    if not credentials:
        return None
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if not payload:
        return None
    
    email = payload.get("sub")
    if not email:
        return None
    
    user_service = UserService(db)
    user = await user_service.get_user_by_email(email)
    return user
