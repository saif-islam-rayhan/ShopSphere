from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== CATEGORY SCHEMAS ====================

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None


class CategoryResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        populate_by_name = True


# ==================== PRODUCT SCHEMAS ====================

class ProductCreate(BaseModel):
    name: str
    slug: str
    description: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category_id: str
    image_urls: List[str]
    discount_percent: float = Field(default=0, ge=0, le=100)
    is_featured: bool = False
    sku: Optional[str] = None
    specifications: Optional[dict] = None
    tags: Optional[List[str]] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    discount_percent: Optional[float] = None
    is_featured: Optional[bool] = None
    specifications: Optional[dict] = None
    tags: Optional[List[str]] = None


class ProductResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    slug: str
    description: str
    price: float
    stock: int
    category_id: str
    image_urls: List[str]
    rating: float
    reviews_count: int
    discount_percent: float
    discounted_price: float
    is_featured: bool
    is_in_stock: bool
    sku: str
    specifications: dict
    tags: List[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True


# ==================== CART SCHEMAS ====================

class CartItemRequest(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


class CartItemResponse(BaseModel):
    product_id: str
    quantity: int
    price: float
    total: float


class CartResponse(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    items: List[CartItemResponse]
    total_items: int
    total_price: float
    updated_at: datetime
    
    class Config:
        populate_by_name = True


# ==================== ORDER SCHEMAS ====================

class OrderItemResponse(BaseModel):
    product_id: str
    quantity: int
    price: float
    total: float


class ShippingAddressRequest(BaseModel):
    street: str
    city: str
    state: str
    postal_code: str
    country: str
    phone: str


class OrderCreate(BaseModel):
    items: List[CartItemRequest]
    total_amount: float
    shipping_address: ShippingAddressRequest
    payment_method: str
    notes: Optional[str] = None


class OrderResponse(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    items: List[OrderItemResponse]
    total_amount: float
    shipping_address: dict
    payment_method: str
    status: str
    transaction_id: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True


class OrderStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None


# ==================== REVIEW SCHEMAS ====================

class ReviewCreate(BaseModel):
    product_id: str
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=10, max_length=500)


class ReviewResponse(BaseModel):
    id: str = Field(alias="_id")
    product_id: str
    user_id: str
    rating: int
    comment: str
    is_verified_purchase: bool
    helpful_count: int
    created_at: datetime
    
    class Config:
        populate_by_name = True


# ==================== WISHLIST SCHEMAS ====================

class WishlistAddRequest(BaseModel):
    product_id: str


class WishlistResponse(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    product_ids: List[str]
    created_at: datetime
    
    class Config:
        populate_by_name = True


# ==================== SEARCH/FILTER SCHEMAS ====================

class SearchFilters(BaseModel):
    query: Optional[str] = None
    category_id: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    rating_min: Optional[float] = None
    in_stock_only: bool = False
    sort_by: str = "created_at"  # created_at, price, rating, popularity
    sort_order: str = "desc"  # asc, desc
    skip: int = 0
    limit: int = 20


class PaginatedResponse(BaseModel):
    data: List[ProductResponse]
    total: int
    skip: int
    limit: int
    total_pages: int


# ==================== ADMIN SCHEMAS ====================

class AdminStatsResponse(BaseModel):
    total_users: int
    total_products: int
    total_orders: int
    total_revenue: float
    pending_orders: int
    recent_orders: List[OrderResponse]


class CategoryStatsResponse(BaseModel):
    category: CategoryResponse
    product_count: int
    total_sales: float


class DashboardResponse(BaseModel):
    stats: AdminStatsResponse
    category_stats: List[CategoryStatsResponse]
    top_products: List[ProductResponse]
    recent_reviews: List[ReviewResponse]
