#!/usr/bin/env python3
"""
Clear test data from MongoDB
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.settings import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

async def clear_test_data():
    """Delete all test users from the database"""
    print("[*] Connecting to MongoDB...")
    
    client = AsyncIOMotorClient(
        settings.MONGODB_URL,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=10000,
    )
    
    try:
        db = client[settings.DATABASE_NAME]
        users_collection = db["users"]
        
        # Get count before
        count_before = await users_collection.count_documents({})
        print(f"[*] Users in database before cleanup: {count_before}")
        
        # List all users before deletion
        print("\n[*] Current users in database:")
        async for user in users_collection.find({}):
            print(f"  - {user['email']} (ID: {user['_id']})")
        
        # Delete all test users (contain test, example, demo keywords)
        test_patterns = ["test", "example", "demo", "user"]
        result = await users_collection.delete_many({
            "email": {
                "$regex": "|".join(test_patterns),
                "$options": "i"
            }
        })
        
        print(f"\n[✓] Deleted {result.deleted_count} test users")
        
        # Get count after
        count_after = await users_collection.count_documents({})
        print(f"[*] Users in database after cleanup: {count_after}")
        
        if count_after > 0:
            print("\n[!] Remaining users:")
            async for user in users_collection.find({}):
                print(f"  - {user['email']} (ID: {user['_id']})")
        else:
            print("[✓] Database is clean! Ready for fresh registration.")
        
    except Exception as e:
        print(f"[✗] Error: {str(e)}")
        raise
    finally:
        client.close()
        print("\n[*] Connection closed")

if __name__ == "__main__":
    asyncio.run(clear_test_data())
