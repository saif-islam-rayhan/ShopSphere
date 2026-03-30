from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from app.core.logger import get_logger
from app.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    DatabaseError
)

logger = get_logger(__name__)


class OrderService:
    """Service layer for order operations"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.orders_collection = db["orders"]
        self.products_collection = db["products"]
        self.users_collection = db["users"]
    
    def _format_doc(self, doc: dict) -> dict:
        if not doc: return doc
        if "_id" in doc: doc["_id"] = str(doc["_id"])
        return doc

    async def create_order(
        self,
        user_id: str,
        items: List[dict],
        total_amount: float,
        shipping_address: dict,
        payment_method: str,
        notes: Optional[str] = None
    ) -> dict:
        """Create a new order"""
        try:
            # Verify user exists
            user = await self.users_collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise ValidationError("User not found")
            
            # Verify products and check stock
            enriched_items = []
            for item in items:
                product = await self.products_collection.find_one(
                    {"_id": ObjectId(item["product_id"])}
                )
                if not product:
                    raise ValidationError(f"Product {item['product_id']} not found")
                
                if product.get("stock", 0) < item["quantity"]:
                    raise ValidationError(
                        f"Insufficient stock for {product['name']}"
                    )
                enriched_items.append({
                    "product_id": item["product_id"],
                    "quantity": item["quantity"],
                    "price": product.get("price", 0),
                    "total": item["quantity"] * product.get("price", 0)
                })
            
            # Create order
            order = {
                "user_id": user_id,
                "items": enriched_items,
                "total_amount": total_amount,
                "shipping_address": shipping_address,
                "payment_method": payment_method,
                "status": "pending",
                "transaction_id": None,
                "notes": notes,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }
            
            result = await self.orders_collection.insert_one(order)
            
            # Reduce stock for each item
            for item in items:
                await self.products_collection.update_one(
                    {"_id": ObjectId(item["product_id"])},
                    {"$inc": {"stock": -item["quantity"]}}
                )
            
            logger.info(
                f"Order created: {result.inserted_id}",
                extra={"user_id": user_id, "amount": total_amount}
            )
            
            return await self.get_order(str(result.inserted_id), user_id)
        
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error creating order: {str(e)}")
            raise DatabaseError("Failed to create order")
    
    async def get_order(self, order_id: str, user_id: str) -> dict:
        """Get order by ID (ensure user owns it)"""
        try:
            order = await self.orders_collection.find_one({
                "_id": ObjectId(order_id),
                "user_id": user_id
            })
            
            if not order:
                raise ResourceNotFoundError("Order not found")
            
            order["id"] = str(order["_id"])
            return order
        
        except Exception as e:
            logger.error(f"Error getting order: {str(e)}")
            raise ResourceNotFoundError("Order not found")
    
    async def get_user_orders(self, user_id: str, skip: int = 0, limit: int = 20) -> tuple:
        """Get all orders for a user with pagination"""
        try:
            total = await self.orders_collection.count_documents({"user_id": user_id})
            
            orders = await self.orders_collection.find({"user_id": user_id}) \
                .sort("created_at", -1) \
                .skip(skip) \
                .limit(limit) \
                .to_list(limit)
            
            for order in orders:
                order["id"] = str(order["_id"])
            
            return orders, total
        
        except Exception as e:
            logger.error(f"Error getting user orders: {str(e)}")
            raise DatabaseError("Failed to get user orders")
    
    async def update_order_status(
        self,
        order_id: str,
        status: str,
        transaction_id: Optional[str] = None,
        notes: Optional[str] = None
    ) -> dict:
        """Update order status (admin operation)"""
        try:
            order = await self.orders_collection.find_one({"_id": ObjectId(order_id)})
            if not order:
                raise ResourceNotFoundError("Order not found")
            
            update_data = {
                "status": status,
                "updated_at": datetime.utcnow()
            }
            
            if transaction_id:
                update_data["transaction_id"] = transaction_id
            
            if notes:
                update_data["notes"] = notes
            
            await self.orders_collection.update_one(
                {"_id": ObjectId(order_id)},
                {"$set": update_data}
            )
            
            logger.info(f"Order status updated", extra={"order_id": order_id, "status": status})
            
            return await self.orders_collection.find_one({"_id": ObjectId(order_id)})
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating order status: {str(e)}")
            raise DatabaseError("Failed to update order status")
    
    async def cancel_order(self, order_id: str, user_id: str) -> dict:
        """Cancel order and restore stock"""
        try:
            order = await self.orders_collection.find_one({
                "_id": ObjectId(order_id),
                "user_id": user_id,
                "status": {"$in": ["pending", "processing"]}
            })
            
            if not order:
                raise ValidationError("Order cannot be cancelled")
            
            # Restore stock
            for item in order.get("items", []):
                await self.products_collection.update_one(
                    {"_id": ObjectId(item["product_id"])},
                    {"$inc": {"stock": item["quantity"]}}
                )
            
            # Update order status
            result = await self.orders_collection.update_one(
                {"_id": ObjectId(order_id)},
                {
                    "$set": {
                        "status": "cancelled",
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            logger.info(f"Order cancelled: {order_id}")
            
            return await self.orders_collection.find_one({"_id": ObjectId(order_id)})
        
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error cancelling order: {str(e)}")
            raise DatabaseError("Failed to cancel order")
    
    async def get_all_orders(self, skip: int = 0, limit: int = 50) -> tuple:
        """Get all orders (admin operation)"""
        try:
            total = await self.orders_collection.count_documents({})
            
            orders = await self.orders_collection.find({}) \
                .sort("created_at", -1) \
                .skip(skip) \
                .limit(limit) \
                .to_list(limit)
            
            for order in orders:
                order["id"] = str(order["_id"])
            
            return orders, total
        
        except Exception as e:
            logger.error(f"Error getting all orders: {str(e)}")
            raise DatabaseError("Failed to get orders")
    
    async def get_order_stats(self) -> dict:
        """Get order statistics (admin operation)"""
        try:
            total_orders = await self.orders_collection.count_documents({})
            pending_orders = await self.orders_collection.count_documents({"status": "pending"})
            
            # Calculate total revenue
            pipeline = [
                {"$match": {"status": {"$in": ["paid", "processing", "shipped", "delivered"]}}},
                {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
            ]
            
            result = await self.orders_collection.aggregate(pipeline).to_list(1)
            total_revenue = result[0]["total"] if result else 0
            
            return {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "total_revenue": total_revenue
            }
        
        except Exception as e:
            logger.error(f"Error getting order stats: {str(e)}")
            raise DatabaseError("Failed to get order statistics")


class ReviewService:
    """Service layer for product reviews"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.reviews_collection = db["reviews"]
        self.products_collection = db["products"]
        self.orders_collection = db["orders"]
    
    async def create_review(
        self,
        product_id: str,
        user_id: str,
        rating: int,
        comment: str
    ) -> dict:
        """Create a product review"""
        try:
            # Check product exists
            product = await self.products_collection.find_one(
                {"_id": ObjectId(product_id)}
            )
            if not product:
                raise ResourceNotFoundError("Product not found")
            
            # Check if user already reviewed this product
            existing = await self.reviews_collection.find_one({
                "product_id": product_id,
                "user_id": user_id
            })
            if existing:
                raise ValidationError("You have already reviewed this product")
            
            # Verify user is verified purchaser (has order with this product)
            order = await self.orders_collection.find_one({
                "user_id": user_id,
                "items.product_id": product_id,
                "status": {"$in": ["delivered", "completed"]}
            })
            
            is_verified = order is not None
            
            review = {
                "product_id": product_id,
                "user_id": user_id,
                "rating": rating,
                "comment": comment,
                "is_verified_purchase": is_verified,
                "helpful_count": 0,
                "created_at": datetime.utcnow()
            }
            
            result = await self.reviews_collection.insert_one(review)
            
            # Update product rating
            await self._update_product_rating(product_id)
            
            logger.info(
                f"Review created: {result.inserted_id}",
                extra={"product_id": product_id, "rating": rating}
            )
            
            return await self.get_review(str(result.inserted_id))
        
        except (ResourceNotFoundError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Error creating review: {str(e)}")
            raise DatabaseError("Failed to create review")
    
    async def get_review(self, review_id: str) -> dict:
        """Get review by ID"""
        try:
            review = await self.reviews_collection.find_one({
                "_id": ObjectId(review_id)
            })
            
            if not review:
                raise ResourceNotFoundError("Review not found")
            
            review["id"] = str(review["_id"])
            return review
        
        except Exception as e:
            logger.error(f"Error getting review: {str(e)}")
            raise ResourceNotFoundError("Review not found")
    
    async def get_product_reviews(self, product_id: str, skip: int = 0, limit: int = 20) -> tuple:
        """Get all reviews for a product"""
        try:
            total = await self.reviews_collection.count_documents({
                "product_id": product_id
            })
            
            reviews = await self.reviews_collection.find({
                "product_id": product_id
            }).sort("created_at", -1) \
                .skip(skip) \
                .limit(limit) \
                .to_list(limit)
            
            for review in reviews:
                review["id"] = str(review["_id"])
            
            return reviews, total
        
        except Exception as e:
            logger.error(f"Error getting product reviews: {str(e)}")
            raise DatabaseError("Failed to get product reviews")
    
    async def delete_review(self, review_id: str, user_id: str) -> bool:
        """Delete review (user or admin)"""
        try:
            review = await self.reviews_collection.find_one({
                "_id": ObjectId(review_id),
                "user_id": user_id
            })
            
            if not review:
                raise ResourceNotFoundError("Review not found")
            
            product_id = review["product_id"]
            
            result = await self.reviews_collection.delete_one({
                "_id": ObjectId(review_id)
            })
            
            if result.deleted_count > 0:
                # Update product rating
                await self._update_product_rating(product_id)
                logger.info(f"Review deleted: {review_id}")
            
            return True
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deleting review: {str(e)}")
            raise DatabaseError("Failed to delete review")
    
    async def _update_product_rating(self, product_id: str):
        """Update product rating based on reviews"""
        try:
            pipeline = [
                {"$match": {"product_id": product_id}},
                {"$group": {
                    "_id": None,
                    "avg_rating": {"$avg": "$rating"},
                    "count": {"$sum": 1}
                }}
            ]
            
            result = await self.reviews_collection.aggregate(pipeline).to_list(1)
            
            if result:
                avg_rating = round(result[0]["avg_rating"], 2)
                count = result[0]["count"]
                
                await self.products_collection.update_one(
                    {"_id": ObjectId(product_id)},
                    {
                        "$set": {
                            "rating": avg_rating,
                            "reviews_count": count
                        }
                    }
                )
            
        except Exception as e:
            logger.error(f"Error updating product rating: {str(e)}")


class WishlistService:
    """Service layer for wishlist operations"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.wishlist_collection = db["wishlists"]
        self.products_collection = db["products"]
    
    async def get_or_create_wishlist(self, user_id: str) -> dict:
        """Get user's wishlist or create if not exists"""
        try:
            wishlist = await self.wishlist_collection.find_one({
                "user_id": user_id
            })
            
            if not wishlist:
                wishlist = {
                    "user_id": user_id,
                    "product_ids": [],
                    "created_at": datetime.utcnow()
                }
                result = await self.wishlist_collection.insert_one(wishlist)
                wishlist["_id"] = result.inserted_id
            
            wishlist["id"] = str(wishlist["_id"])
            return wishlist
        
        except Exception as e:
            logger.error(f"Error getting/creating wishlist: {str(e)}")
            raise DatabaseError("Failed to manage wishlist")
    
    async def add_to_wishlist(self, user_id: str, product_id: str) -> dict:
        """Add product to wishlist"""
        try:
            # Verify product exists
            product = await self.products_collection.find_one({
                "_id": ObjectId(product_id)
            })
            
            if not product:
                raise ResourceNotFoundError("Product not found")
            
            # Get or create wishlist
            wishlist = await self.get_or_create_wishlist(user_id)
            
            # Add product if not already there
            if product_id not in wishlist.get("product_ids", []):
                await self.wishlist_collection.update_one(
                    {"user_id": user_id},
                    {"$push": {"product_ids": product_id}}
                )
                
                logger.info(
                    f"Product added to wishlist",
                    extra={"user_id": user_id, "product_id": product_id}
                )
            
            return await self.get_or_create_wishlist(user_id)
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error adding to wishlist: {str(e)}")
            raise DatabaseError("Failed to add to wishlist")
    
    async def remove_from_wishlist(self, user_id: str, product_id: str) -> dict:
        """Remove product from wishlist"""
        try:
            await self.wishlist_collection.update_one(
                {"user_id": user_id},
                {"$pull": {"product_ids": product_id}}
            )
            
            logger.info(
                f"Product removed from wishlist",
                extra={"user_id": user_id, "product_id": product_id}
            )
            
            return await self.get_or_create_wishlist(user_id)
        
        except Exception as e:
            logger.error(f"Error removing from wishlist: {str(e)}")
            raise DatabaseError("Failed to remove from wishlist")
