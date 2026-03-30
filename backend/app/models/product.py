from datetime import datetime
from bson import ObjectId
from typing import Optional, List


class Category:
    """Product Category Model"""
    
    def __init__(
        self,
        name: str,
        description: Optional[str] = None,
        image_url: Optional[str] = None,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
    ):
        self._id = _id or ObjectId()
        self.name = name
        self.description = description
        self.image_url = image_url
        self.created_at = created_at or datetime.utcnow()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "name": self.name,
            "description": self.description,
            "image_url": self.image_url,
            "created_at": self.created_at,
        }
    
    @staticmethod
    def from_dict(data):
        return Category(
            name=data.get("name"),
            description=data.get("description"),
            image_url=data.get("image_url"),
            _id=data.get("_id"),
            created_at=data.get("created_at"),
        )


class Product:
    """Product Model - The core of e-commerce"""
    
    def __init__(
        self,
        name: str,
        slug: str,
        description: str,
        price: float,
        stock: int,
        category_id: str,
        image_urls: List[str],
        rating: float = 0.0,
        reviews_count: int = 0,
        discount_percent: float = 0,
        is_featured: bool = False,
        sku: Optional[str] = None,
        specifications: Optional[dict] = None,
        tags: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()
        self.name = name
        self.slug = slug  # URL friendly
        self.description = description
        self.price = price
        self.stock = stock
        self.category_id = category_id
        self.image_urls = image_urls
        self.rating = rating
        self.reviews_count = reviews_count
        self.discount_percent = discount_percent
        self.is_featured = is_featured
        self.sku = sku or str(self._id)[:8]
        self.specifications = specifications or {}
        self.tags = tags or []
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    @property
    def discounted_price(self) -> float:
        """Calculate discounted price"""
        if self.discount_percent > 0:
            return round(self.price * (1 - self.discount_percent / 100), 2)
        return self.price
    
    @property
    def is_in_stock(self) -> bool:
        """Check if product is in stock"""
        return self.stock > 0
    
    def to_dict(self):
        return {
            "_id": self._id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
            "category_id": self.category_id,
            "image_urls": self.image_urls,
            "rating": self.rating,
            "reviews_count": self.reviews_count,
            "discount_percent": self.discount_percent,
            "is_featured": self.is_featured,
            "sku": self.sku,
            "specifications": self.specifications,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
    
    @staticmethod
    def from_dict(data):
        return Product(
            name=data.get("name"),
            slug=data.get("slug"),
            description=data.get("description"),
            price=data.get("price"),
            stock=data.get("stock"),
            category_id=data.get("category_id"),
            image_urls=data.get("image_urls", []),
            rating=data.get("rating", 0),
            reviews_count=data.get("reviews_count", 0),
            discount_percent=data.get("discount_percent", 0),
            is_featured=data.get("is_featured", False),
            sku=data.get("sku"),
            specifications=data.get("specifications"),
            tags=data.get("tags"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            _id=data.get("_id"),
        )


class CartItem:
    """Shopping Cart Item"""
    
    def __init__(
        self,
        product_id: str,
        quantity: int,
        price: float,  # Price at time of adding
    ):
        self.product_id = product_id
        self.quantity = quantity
        self.price = price
    
    @property
    def total(self) -> float:
        return self.price * self.quantity
    
    def to_dict(self):
        return {
            "product_id": self.product_id,
            "quantity": self.quantity,
            "price": self.price,
        }
    
    @staticmethod
    def from_dict(data):
        return CartItem(
            product_id=data.get("product_id"),
            quantity=data.get("quantity"),
            price=data.get("price"),
        )


class Cart:
    """Shopping Cart Model"""
    
    def __init__(
        self,
        user_id: str,
        items: Optional[List[CartItem]] = None,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        self._id = _id or ObjectId()
        self.user_id = user_id
        self.items = items or []
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self.items)
    
    @property
    def total_price(self) -> float:
        return sum(item.total for item in self.items)
    
    def add_item(self, product_id: str, quantity: int, price: float):
        """Add or update item in cart"""
        for item in self.items:
            if item.product_id == product_id:
                item.quantity += quantity
                return
        self.items.append(CartItem(product_id, quantity, price))
    
    def remove_item(self, product_id: str):
        """Remove item from cart"""
        self.items = [item for item in self.items if item.product_id != product_id]
    
    def clear(self):
        """Clear cart"""
        self.items = []
    
    def to_dict(self):
        return {
            "_id": self._id,
            "user_id": self.user_id,
            "items": [item.to_dict() for item in self.items],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
    
    @staticmethod
    def from_dict(data):
        items = [CartItem.from_dict(item) for item in data.get("items", [])]
        return Cart(
            user_id=data.get("user_id"),
            items=items,
            _id=data.get("_id"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )


class Order:
    """Order Model"""
    
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_PROCESSING = "processing"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"
    
    def __init__(
        self,
        user_id: str,
        items: List[CartItem],
        total_amount: float,
        shipping_address: dict,
        payment_method: str,
        status: str = STATUS_PENDING,
        transaction_id: Optional[str] = None,
        notes: Optional[str] = None,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        self._id = _id or ObjectId()
        self.user_id = user_id
        self.items = items
        self.total_amount = total_amount
        self.shipping_address = shipping_address
        self.payment_method = payment_method
        self.status = status
        self.transaction_id = transaction_id
        self.notes = notes
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "user_id": self.user_id,
            "items": [item.to_dict() for item in self.items],
            "total_amount": self.total_amount,
            "shipping_address": self.shipping_address,
            "payment_method": self.payment_method,
            "status": self.status,
            "transaction_id": self.transaction_id,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
    
    @staticmethod
    def from_dict(data):
        items = [CartItem.from_dict(item) for item in data.get("items", [])]
        return Order(
            user_id=data.get("user_id"),
            items=items,
            total_amount=data.get("total_amount"),
            shipping_address=data.get("shipping_address"),
            payment_method=data.get("payment_method"),
            status=data.get("status", Order.STATUS_PENDING),
            transaction_id=data.get("transaction_id"),
            notes=data.get("notes"),
            _id=data.get("_id"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )


class Review:
    """Product Review Model"""
    
    def __init__(
        self,
        product_id: str,
        user_id: str,
        rating: int,  # 1-5
        comment: str,
        is_verified_purchase: bool = False,
        helpful_count: int = 0,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
    ):
        self._id = _id or ObjectId()
        self.product_id = product_id
        self.user_id = user_id
        self.rating = rating
        self.comment = comment
        self.is_verified_purchase = is_verified_purchase
        self.helpful_count = helpful_count
        self.created_at = created_at or datetime.utcnow()
    
    def to_dict(self):
        return {
            "_id": self._id,
            "product_id": self.product_id,
            "user_id": self.user_id,
            "rating": self.rating,
            "comment": self.comment,
            "is_verified_purchase": self.is_verified_purchase,
            "helpful_count": self.helpful_count,
            "created_at": self.created_at,
        }
    
    @staticmethod
    def from_dict(data):
        return Review(
            product_id=data.get("product_id"),
            user_id=data.get("user_id"),
            rating=data.get("rating"),
            comment=data.get("comment"),
            is_verified_purchase=data.get("is_verified_purchase", False),
            helpful_count=data.get("helpful_count", 0),
            _id=data.get("_id"),
            created_at=data.get("created_at"),
        )


class Wishlist:
    """User Wishlist"""
    
    def __init__(
        self,
        user_id: str,
        product_ids: Optional[List[str]] = None,
        _id: Optional[ObjectId] = None,
        created_at: Optional[datetime] = None,
    ):
        self._id = _id or ObjectId()
        self.user_id = user_id
        self.product_ids = product_ids or []
        self.created_at = created_at or datetime.utcnow()
    
    def add_product(self, product_id: str):
        """Add product to wishlist"""
        if product_id not in self.product_ids:
            self.product_ids.append(product_id)
    
    def remove_product(self, product_id: str):
        """Remove product from wishlist"""
        self.product_ids = [pid for pid in self.product_ids if pid != product_id]
    
    def to_dict(self):
        return {
            "_id": self._id,
            "user_id": self.user_id,
            "product_ids": self.product_ids,
            "created_at": self.created_at,
        }
    
    @staticmethod
    def from_dict(data):
        return Wishlist(
            user_id=data.get("user_id"),
            product_ids=data.get("product_ids", []),
            _id=data.get("_id"),
            created_at=data.get("created_at"),
        )
