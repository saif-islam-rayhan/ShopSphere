#!/usr/bin/env python3
"""
Clear ALL users from MongoDB for fresh start
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.settings import settings

async def clear_all_users():
    """Delete ALL users from the database"""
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
        print(f"[*] Users in database: {count_before}")
        
        if count_before > 0:
            print("\n[*] Current users:")
            async for user in users_collection.find({}):
                print(f"  - {user['email']}")
            
            # Ask for confirmation
            response = input("\n[!] Delete ALL users? (yes/no): ").strip().lower()
            if response == "yes":
                result = await users_collection.delete_many({})
                print(f"\n[✓] Deleted {result.deleted_count} users")
                count_after = await users_collection.count_documents({})
                print(f"[✓] Database is now clean! ({count_after} users remaining)")
            else:
                print("[*] Cancelled.")
        else:
            print("[✓] Database is already clean!")
        
    except Exception as e:
        print(f"[✗] Error: {str(e)}")
        raise
    finally:
        client.close()
        print("[*] Connection closed")

if __name__ == "__main__":
    asyncio.run(clear_all_users())
