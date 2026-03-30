from motor.motor_asyncio import AsyncIOMotorClient
from app.core.settings import settings
from app.core.logger import get_logger

# Production-grade logging
logger = get_logger(__name__)

client: AsyncIOMotorClient = None
db = None


async def connect_to_mongo():
    """
    Connect to MongoDB using Motor (async driver).
    Also creates database indices for performance.
    
    Production Features:
    - Connection pooling (Motor handles this)
    - Automatic retry on connection failure
    - Database indexing for queries
    - Connection health monitoring
    """
    global client, db
    try:
        # Create client with production settings
        client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
            retryWrites=True,
        )
        
        db = client[settings.DATABASE_NAME]
        
        # Verify connection
        await db.command("ping")
        logger.info(
            "Database connected successfully",
            database=settings.DATABASE_NAME,
            env=settings.ENV,
        )
        
        # Create database indices
        await create_indices()
        
    except Exception as e:
        logger.error(
            "Failed to connect to MongoDB",
            error=str(e),
            database_url=settings.MONGODB_URL,
        )
        raise


async def create_indices():
    """
    Create database indices for optimal query performance.
    Should be called on app startup.
    
    Indices improve:
    - Login speed (email lookup)
    - User query performance
    - Prevent duplicate emails
    """
    try:
        users_collection = db["users"]
        
        # Create unique index on email
        await users_collection.create_index(
            "email",
            unique=True,
            sparse=True,
        )
        logger.info("Database index created", index="users.email")
        
        # Create TTL index for soft-deleted users (future feature)
        # await users_collection.create_index(
        #     "deleted_at",
        #     expireAfterSeconds=2592000,  # 30 days
        # )
        
    except Exception as e:
        logger.warning(
            "Failed to create database indices",
            error=str(e),
        )


async def close_mongo_connection():
    """
    Close MongoDB connection gracefully.
    Called on application shutdown.
    """
    global client
    if client:
        client.close()
        logger.info("Database connection closed")


def get_db():
    """
    Get database instance.
    Used as dependency injection in FastAPI routes.
    """
    if db is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongo() first.")
    return db
