from bson import ObjectId
from app.models.user import User
from app.core.security import hash_password, verify_password
from app.core.logger import get_logger
from app.core.exceptions import (
    ValidationError,
    ResourceNotFoundError,
    ConflictError,
    DatabaseError,
)
from typing import Optional
import re

logger = get_logger(__name__)


class UserService:
    """
    Service layer for user operations.
    Handles all database interactions for users.
    
    Benefits:
    - Centralized business logic
    - Easy testing
    - Reusable across endpoints
    - Consistent error handling
    """
    
    def __init__(self, db):
        self.db = db
        self.collection = db["users"]
    
    @staticmethod
    def _validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def _validate_password(password: str) -> bool:
        """Validate password requirements"""
        if len(password) < 6:
            return False
        if len(password) > 128:
            return False
        return True
    
    async def create_user(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
    ) -> User:
        """
        Create a new user.
        
        Raises:
        - ValidationError: Invalid input
        - ConflictError: Email already exists
        - DatabaseError: Database operation failed
        """
        try:
            # Validate inputs
            if not self._validate_email(email):
                logger.warning("Invalid email format attempted", email=email)
                raise ValidationError(
                    "Invalid email format",
                    details={"field": "email"},
                )
            
            if not self._validate_password(password):
                raise ValidationError(
                    "Password must be 6-128 characters",
                    details={"field": "password"},
                )
            
            # Validate names (should have defaults from register endpoint, but check anyway)
            if not first_name or not last_name:
                first_name = first_name or "User"
                last_name = last_name or "Account"
            
            # Check if email already exists
            existing_user = await self.collection.find_one({"email": email.lower()})
            if existing_user:
                logger.warning("Duplicate email registration attempt", email=email)
                raise ConflictError(
                    "Email already registered",
                    details={"field": "email"},
                )
            
            # Create user
            user = User(
                email=email.lower(),
                password_hash=hash_password(password),
                first_name=first_name.strip(),
                last_name=last_name.strip(),
            )
            
            result = await self.collection.insert_one(user.to_dict())
            user._id = result.inserted_id
            
            logger.info(
                "User created successfully",
                user_id=str(user._id),
                email=email,
            )
            return user
            
        except (ValidationError, ConflictError):
            raise
        except Exception as e:
            logger.error(
                "Failed to create user",
                error=str(e),
                email=email,
            )
            raise DatabaseError("Failed to create user")
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            user_doc = await self.collection.find_one({"email": email.lower()})
            if user_doc:
                return User.from_dict(user_doc)
            return None
        except Exception as e:
            logger.error("Failed to fetch user by email", error=str(e))
            return None
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            user_doc = await self.collection.find_one({"_id": ObjectId(user_id)})
            if user_doc:
                return User.from_dict(user_doc)
            return None
        except Exception as e:
            logger.error("Failed to fetch user by ID", error=str(e), user_id=user_id)
            return None
    
    async def verify_password(self, email: str, password: str) -> Optional[User]:
        """
        Verify user credentials.
        Returns user if credentials are correct, None otherwise.
        """
        try:
            user = await self.get_user_by_email(email)
            if user and verify_password(password, user.password_hash):
                logger.info("User login successful", email=email)
                return user
            
            logger.warning("Failed login attempt", email=email)
            return None
        except Exception as e:
            logger.error("Password verification failed", error=str(e))
            return None
    
    async def update_user(self, user_id: str, update_data: dict) -> Optional[User]:
        """
        Update user profile.
        
        Raises:
        - ResourceNotFoundError: User not found
        - DatabaseError: Update failed
        """
        try:
            # Remove sensitive fields from update
            update_data.pop("password_hash", None)
            update_data.pop("is_admin", None)
            update_data.pop("_id", None)
            update_data.pop("email", None)
            
            from datetime import datetime
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)},
                {"$set": update_data},
                return_document=True,
            )
            
            if not result:
                raise ResourceNotFoundError(
                    "User not found",
                    details={"user_id": user_id},
                )
            
            logger.info("User updated successfully", user_id=user_id)
            return User.from_dict(result)
            
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error("Failed to update user", error=str(e), user_id=user_id)
            raise DatabaseError("Failed to update user")
    
    async def delete_user(self, user_id: str) -> bool:
        """
        Delete user (hard delete).
        In production, consider soft delete instead.
        """
        try:
            result = await self.collection.delete_one({"_id": ObjectId(user_id)})
            
            if result.deleted_count > 0:
                logger.info("User deleted", user_id=user_id)
                return True
            
            logger.warning("User not found for deletion", user_id=user_id)
            return False
        except Exception as e:
            logger.error("Failed to delete user", error=str(e), user_id=user_id)
            return False
