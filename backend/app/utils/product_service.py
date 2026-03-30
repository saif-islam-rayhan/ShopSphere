from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from app.models.product import Product, Category
from app.core.logger import get_logger
from app.core.exceptions import (
    ResourceNotFoundError,
    ValidationError,
    ConflictError,
    DatabaseError
)

logger = get_logger(__name__)


class ProductService:
    """Service layer for product operations"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.products_collection = db["products"]
        self.categories_collection = db["categories"]
    
    def _format_doc(self, doc: dict) -> dict:
        """Helper to convert ObjectId to string safely for Pydantic"""
        if not doc: return doc
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])
            doc["id"] = doc["_id"]
        return doc

    # ==================== CATEGORY OPERATIONS ====================
    
    async def create_category(self, name: str, description: Optional[str] = None, image_url: Optional[str] = None) -> dict:
        """Create a new category"""
        try:
            # Check if category exists
            existing = await self.categories_collection.find_one({"name": name})
            if existing:
                raise ConflictError(f"Category '{name}' already exists")
            
            category = Category(name=name, description=description, image_url=image_url)
            result = await self.categories_collection.insert_one(category.to_dict())
            
            logger.info(f"Category created: {result.inserted_id}", extra={"category_name": name})
            return self._format_doc(await self.get_category(str(result.inserted_id)))
        
        except ConflictError:
            raise
        except Exception as e:
            logger.error(f"Error creating category: {str(e)}")
            raise DatabaseError("Failed to create category")
    
    async def get_category(self, category_id: str) -> dict:
        """Get category by ID"""
        try:
            category = await self.categories_collection.find_one({"_id": ObjectId(category_id)})
            if not category:
                raise ResourceNotFoundError(f"Category '{category_id}' not found")
            
            return self._format_doc(category)
        
        except Exception as e:
            logger.error(f"Error getting category: {str(e)}")
            raise ResourceNotFoundError(f"Category not found")
    
    async def list_categories(self) -> List[dict]:
        """List all categories"""
        try:
            categories = await self.categories_collection.find().to_list(None)
            return [self._format_doc(cat) for cat in categories]
        
        except Exception as e:
            logger.error(f"Error listing categories: {str(e)}")
            raise DatabaseError("Failed to list categories")
    
    async def delete_category(self, category_id: str) -> bool:
        """Delete a category (if no products use it)"""
        try:
            # Check if products use this category
            product_count = await self.products_collection.count_documents(
                {"category_id": category_id}
            )
            
            if product_count > 0:
                raise ConflictError(f"Cannot delete category with {product_count} products")
            
            result = await self.categories_collection.delete_one({"_id": ObjectId(category_id)})
            
            if result.deleted_count == 0:
                raise ResourceNotFoundError(f"Category not found")
            
            logger.info(f"Category deleted: {category_id}")
            return True
        
        except (ConflictError, ResourceNotFoundError):
            raise
        except Exception as e:
            logger.error(f"Error deleting category: {str(e)}")
            raise DatabaseError("Failed to delete category")
    
    # ==================== PRODUCT OPERATIONS ====================
    
    async def create_product(self, product_data: dict) -> dict:
        """Create a new product"""
        try:
            # Validate category exists
            category = await self.categories_collection.find_one(
                {"_id": ObjectId(product_data["category_id"])}
            )
            if not category:
                raise ValidationError("Invalid category_id")
            
            # Check slug uniqueness
            existing = await self.products_collection.find_one({"slug": product_data["slug"]})
            if existing:
                raise ConflictError(f"Product with slug '{product_data['slug']}' already exists")
            
            product = Product(**product_data)
            result = await self.products_collection.insert_one(product.to_dict())
            
            logger.info(f"Product created: {result.inserted_id}", extra={"product_name": product_data["name"]})
            return self._format_doc(await self.get_product(str(result.inserted_id)))
        
        except (ValidationError, ConflictError):
            raise
        except Exception as e:
            logger.error(f"Error creating product: {str(e)}")
            raise DatabaseError("Failed to create product")
    
    async def get_product(self, product_id: str) -> dict:
        """Get product by ID"""
        try:
            product = await self.products_collection.find_one({"_id": ObjectId(product_id)})
            if not product:
                raise ResourceNotFoundError(f"Product not found")
            
            return self._format_doc(product)
        
        except Exception as e:
            logger.error(f"Error getting product: {str(e)}")
            raise ResourceNotFoundError("Product not found")
    
    async def get_product_by_slug(self, slug: str) -> dict:
        """Get product by slug"""
        try:
            product = await self.products_collection.find_one({"slug": slug})
            if not product:
                raise ResourceNotFoundError(f"Product not found")
            
            return self._format_doc(product)
        
        except Exception as e:
            logger.error(f"Error getting product by slug: {str(e)}")
            raise ResourceNotFoundError("Product not found")
    
    async def search_products(self, filters: dict) -> tuple:
        """Search and filter products with pagination"""
        try:
            query = {}
            
            # Text search
            if filters.get("query"):
                query["$text"] = {"$search": filters["query"]}
            
            # Category filter
            if filters.get("category_id"):
                query["category_id"] = filters["category_id"]
            
            # Price range
            if filters.get("min_price") is not None or filters.get("max_price") is not None:
                price_query = {}
                if filters.get("min_price") is not None:
                    price_query["$gte"] = filters["min_price"]
                if filters.get("max_price") is not None:
                    price_query["$lte"] = filters["max_price"]
                query["price"] = price_query
            
            # In stock filter
            if filters.get("in_stock_only"):
                query["stock"] = {"$gt": 0}
            
            # Rating filter
            if filters.get("rating_min"):
                query["rating"] = {"$gte": filters["rating_min"]}
            
            # Sorting
            sort_by = filters.get("sort_by", "created_at")
            sort_order = -1 if filters.get("sort_order") == "desc" else 1
            
            # Count total
            total = await self.products_collection.count_documents(query)
            
            # Fetch with pagination
            skip = filters.get("skip", 0)
            limit = filters.get("limit", 20)
            
            products = await self.products_collection.find(query) \
                .sort(sort_by, sort_order) \
                .skip(skip) \
                .limit(limit) \
                .to_list(limit)
            
            for product in products:
                product["id"] = str(product["_id"])
            
            logger.info(f"Products searched", extra={
                "query": filters.get("query"),
                "results": len(products),
                "total": total
            })
            
            return products, total
        
        except Exception as e:
            logger.error(f"Error searching products: {str(e)}")
            raise DatabaseError("Failed to search products")
    
    async def update_product(self, product_id: str, update_data: dict) -> dict:
        """Update product"""
        try:
            # Check product exists
            product = await self.products_collection.find_one({"_id": ObjectId(product_id)})
            if not product:
                raise ResourceNotFoundError("Product not found")
            
            # Remove None values
            update_data = {k: v for k, v in update_data.items() if v is not None}
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.products_collection.update_one(
                {"_id": ObjectId(product_id)},
                {"$set": update_data}
            )
            
            if result.modified_count == 0:
                logger.warning(f"Product not modified: {product_id}")
            
            logger.info(f"Product updated: {product_id}")
            return await self.get_product(product_id)
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating product: {str(e)}")
            raise DatabaseError("Failed to update product")
    
    async def update_stock(self, product_id: str, quantity_change: int) -> dict:
        """Update product stock (reduce when order is placed)"""
        try:
            product = await self.products_collection.find_one({"_id": ObjectId(product_id)})
            if not product:
                raise ResourceNotFoundError("Product not found")
            
            new_stock = product.get("stock", 0) + quantity_change
            
            if new_stock < 0:
                raise ValidationError(f"Insufficient stock. Available: {product.get('stock', 0)}")
            
            result = await self.products_collection.update_one(
                {"_id": ObjectId(product_id)},
                {
                    "$set": {
                        "stock": new_stock,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            logger.info(f"Stock updated for product {product_id}", extra={"change": quantity_change})
            return await self.get_product(product_id)
        
        except (ResourceNotFoundError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Error updating stock: {str(e)}")
            raise DatabaseError("Failed to update stock")
    
    async def delete_product(self, product_id: str) -> bool:
        """Delete product"""
        try:
            result = await self.products_collection.delete_one({"_id": ObjectId(product_id)})
            
            if result.deleted_count == 0:
                raise ResourceNotFoundError("Product not found")
            
            logger.info(f"Product deleted: {product_id}")
            return True
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deleting product: {str(e)}")
            raise DatabaseError("Failed to delete product")
    
    async def get_featured_products(self, limit: int = 8) -> List[dict]:
        """Get featured products"""
        try:
            products = await self.products_collection.find({"is_featured": True}) \
                .limit(limit) \
                .to_list(limit)
            
            return [self._format_doc(p) for product in products], total
        
        except Exception as e:
            logger.error(f"Error getting featured products: {str(e)}")
            raise DatabaseError("Failed to get featured products")
    
    async def get_products_by_category(self, category_id: str, limit: int = 20) -> List[dict]:
        """Get products by category"""
        try:
            products = await self.products_collection.find({"category_id": category_id}) \
                .limit(limit) \
                .to_list(limit)
            
            for product in products:
                product["id"] = str(product["_id"])
            
            return products
        
        except Exception as e:
            logger.error(f"Error getting products by category: {str(e)}")
            raise DatabaseError("Failed to get products by category")


class CartService:
    """Service layer for cart operations"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.cart_collection = db["carts"]
        self.products_collection = db["products"]
    
    def _format_cart(self, cart: dict) -> dict:
        """Calculate totals required by the CartResponse schema"""
        if not cart: return cart
        items = cart.get("items", [])
        cart["total_items"] = sum(item["quantity"] for item in items)
        cart["total_price"] = sum(item["quantity"] * item.get("price", 0) for item in items)
        for item in items:
            item["total"] = item["quantity"] * item.get("price", 0)
        if "_id" in cart: cart["_id"] = str(cart["_id"])
        return cart

    async def get_or_create_cart(self, user_id: str) -> dict:
        """Get user's cart or create if not exists"""
        try:
            cart = await self.cart_collection.find_one({"user_id": user_id})
            
            if not cart:
                cart = {
                    "user_id": user_id,
                    "items": [],
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                }
                result = await self.cart_collection.insert_one(cart)
                cart["_id"] = result.inserted_id
            
            return self._format_cart(cart)
        
        except Exception as e:
            logger.error(f"Error getting/creating cart: {str(e)}")
            raise DatabaseError("Failed to manage cart")
    
    async def add_to_cart(self, user_id: str, product_id: str, quantity: int) -> dict:
        """Add product to cart"""
        try:
            # Get product to fetch current price
            product = await self.products_collection.find_one({"_id": ObjectId(product_id)})
            if not product:
                raise ResourceNotFoundError("Product not found")
            
            if product.get("stock", 0) < quantity:
                raise ValidationError(f"Only {product.get('stock', 0)} items available")
            
            # Get or create cart
            cart = await self.get_or_create_cart(user_id)
            
            # Check if product already in cart
            existing_item = None
            for item in cart.get("items", []):
                if item["product_id"] == product_id:
                    existing_item = item
                    break
            
            if existing_item:
                existing_item["quantity"] += quantity
            else:
                cart["items"].append({
                    "product_id": product_id,
                    "quantity": quantity,
                    "price": product.get("price", 0)
                })
            
            cart["updated_at"] = datetime.utcnow()
            
            await self.cart_collection.update_one(
                {"user_id": user_id},
                {"$set": {"items": cart["items"], "updated_at": cart["updated_at"]}}
            )
            
            logger.info(f"Item added to cart", extra={"user_id": user_id, "product_id": product_id})
            return self._format_cart(cart)
        
        except (ResourceNotFoundError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Error adding to cart: {str(e)}")
            raise DatabaseError("Failed to add to cart")
    
    async def remove_from_cart(self, user_id: str, product_id: str) -> dict:
        """Remove product from cart"""
        try:
            cart = await self.cart_collection.find_one({"user_id": user_id})
            if not cart:
                raise ResourceNotFoundError("Cart not found")
            
            cart["items"] = [item for item in cart.get("items", []) if item["product_id"] != product_id]
            cart["updated_at"] = datetime.utcnow()
            
            await self.cart_collection.update_one(
                {"user_id": user_id},
                {"$set": {"items": cart["items"], "updated_at": cart["updated_at"]}}
            )
            
            logger.info(f"Item removed from cart", extra={"user_id": user_id, "product_id": product_id})
            return cart
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error removing from cart: {str(e)}")
            raise DatabaseError("Failed to remove from cart")
    
    async def update_cart_item(self, user_id: str, product_id: str, quantity: int) -> dict:
        """Update quantity of item in cart"""
        try:
            if quantity <= 0:
                return await self.remove_from_cart(user_id, product_id)
            
            cart = await self.cart_collection.find_one({"user_id": user_id})
            if not cart:
                raise ResourceNotFoundError("Cart not found")
            
            for item in cart.get("items", []):
                if item["product_id"] == product_id:
                    item["quantity"] = quantity
                    break
            
            cart["updated_at"] = datetime.utcnow()
            
            await self.cart_collection.update_one(
                {"user_id": user_id},
                {"$set": {"items": cart["items"], "updated_at": cart["updated_at"]}}
            )
            
            return cart
        
        except ResourceNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating cart item: {str(e)}")
            raise DatabaseError("Failed to update cart item")
    
    async def clear_cart(self, user_id: str) -> dict:
        """Clear user's cart"""
        try:
            await self.cart_collection.update_one(
                {"user_id": user_id},
                {"$set": {"items": [], "updated_at": datetime.utcnow()}}
            )
            
            return await self.get_or_create_cart(user_id)
        
        except Exception as e:
            logger.error(f"Error clearing cart: {str(e)}")
            raise DatabaseError("Failed to clear cart")
