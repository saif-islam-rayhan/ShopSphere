from fastapi import APIRouter, Depends, HTTPException, Request, status
from datetime import timedelta
from app.core.database import get_db
from app.core.security import create_access_token
from app.core.settings import settings
from app.core.logger import get_logger
from app.core.rate_limiter import check_rate_limit
from app.core.exceptions import (
    AuthenticationError,
    ValidationError,
    ConflictError,
    to_http_exception,
)
from app.schemas.user import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.utils.user_service import UserService
from app.utils.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])
logger = get_logger(__name__)


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    request: Request,
    data: RegisterRequest,
    db = Depends(get_db),
):
    """
    Register a new user.
    
    Industry Features:
    - Rate limiting (10 registrations per hour per IP)
    - Input validation with detailed error messages
    - Logging of registration attempts
    - Trimmed email (lowercase for consistency)
    - Password strength requirements
    
    Args:
    - email: User email (must be unique)
    - password: Password (minimum 6 characters)
    - first_name: User's first name (optional - derived from email if not provided)
    - last_name: User's last name (optional)
    
    Returns:
    - access_token: JWT token for authentication
    """
    try:
        # Check rate limit
        await check_rate_limit(request, "auth_register")
        
        logger.info("Registration attempt", email=data.email)
        
        # Generate default names if not provided
        first_name = data.first_name if data.first_name else data.email.split("@")[0].capitalize()
        last_name = data.last_name if data.last_name else "User"
        
        user_service = UserService(db)
        user = await user_service.create_user(
            email=data.email,
            password=data.password,
            first_name=first_name,
            last_name=last_name,
        )
        
        # Create JWT token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires,
        )
        
        logger.info(
            "User registered successfully",
            user_id=str(user._id),
            email=user.email,
        )
        
        return {"access_token": access_token, "token_type": "bearer"}
    
    except (ValidationError, ConflictError) as e:
        logger.warning("Registration validation failed", error=e.message)
        raise to_http_exception(e)
    except Exception as e:
        logger.error("Registration failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed",
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    data: LoginRequest,
    db = Depends(get_db),
):
    """
    Login with email and password.
    
    Industry Features:
    - Rate limiting (5 attempts per 5 minutes per IP)
    - Logging of login attempts (success and failure)
    - No user enumeration (same error for invalid email or password)
    - JWT token generation
    
    Args:
    - email: User email
    - password: User password
    
    Returns:
    - access_token: JWT token for authenticated requests
    - token_type: Bearer token type
    """
    try:
        # Check rate limit
        await check_rate_limit(request, "auth_login")
        
        user_service = UserService(db)
        user = await user_service.verify_password(data.email, data.password)
        
        if not user:
            # Don't reveal if email exists (security best practice)
            logger.warning("Failed login attempt", email=data.email)
            raise AuthenticationError("Invalid email or password")
        
        # Create JWT token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires,
        )
        
        logger.info(
            "User login successful",
            user_id=str(user._id),
            email=user.email,
        )
        
        return {"access_token": access_token, "token_type": "bearer"}
    
    except AuthenticationError as e:
        raise to_http_exception(e)
    except Exception as e:
        logger.error("Login failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed",
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user = Depends(get_current_user),
):
    """
    Get current authenticated user info.
    
    Industry Features:
    - Requires valid JWT token in Authorization header
    - Returns complete user profile
    - Excludes sensitive fields
    
    Returns:
    - User profile information (without password)
    """
    logger.info("User profile requested", user_id=str(current_user._id))
    
    return {
        "_id": str(current_user._id),
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "phone": current_user.phone,
        "profile_image": current_user.profile_image,
        "is_admin": current_user.is_admin,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at,
    }


@router.post("/logout")
async def logout(current_user = Depends(get_current_user)):
    """
    Logout endpoint.
    
    Frontend should:
    1. Call this endpoint
    2. Clear token from localStorage
    3. Clear user from state management
    4. Redirect to login page
    
    Note: JWT is stateless, so logout is client-side.
    Token remains valid until expiry. For instant logout,
    use token blacklist/revocation list (future feature).
    """
    logger.info(
        "User logout",
        user_id=str(current_user._id),
        email=current_user.email,
    )
    
    return {
        "message": "Successfully logged out",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
    }


@router.get("/health", tags=["health check"])
async def auth_health():
    """
    Health check endpoint for auth service.
    Used by load balancers and monitoring systems.
    """
    return {
        "status": "healthy",
        "service": "auth",
        "version": "1.0.0",
    }
