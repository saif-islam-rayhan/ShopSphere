from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from app.core.settings import settings


def hash_password(password: str) -> str:
    """Hash password using bcrypt directly. Truncates to 72 bytes due to bcrypt limitation."""
    # Bcrypt has a 72-byte limit
    truncated = password[:72] if len(password) > 72 else password
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(truncated.encode('utf-8'), salt).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash using bcrypt directly. Handles bcrypt 72-byte limit."""
    try:
        # Bcrypt has a 72-byte limit
        truncated = plain_password[:72] if len(plain_password) > 72 else plain_password
        return bcrypt.checkpw(truncated.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode JWT token and return payload"""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None
