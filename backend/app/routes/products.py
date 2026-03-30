from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.utils.product_service import ProductService, CartService
from app.utils.order_service import OrderService, ReviewService, WishlistService
from app.utils.deps import get_current_user
from app.core.database import get_db
from app.schemas.product import (
    CategoryCreate, CategoryResponse, ProductCreate, ProductUpdate, ProductResponse,
    CartItemRequest, CartResponse, OrderCreate, OrderResponse, OrderStatusUpdate,
    ReviewCreate, ReviewResponse, WishlistAddRequest, WishlistResponse,
    SearchFilters, PaginatedResponse
)
from app.core.exceptions import ValidationError
from app.core.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["products"])


# ==================== CATEGORY ENDPOINTS ====================

@router.post("/categories", response_model=CategoryResponse, status_code=201)
async def create_category(
    category: CategoryCreate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Create a new product category (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    try:
        result = await service.create_category(
            name=category.name,
            description=category.description,
            image_url=category.image_url
        )
        return result
    except Exception as e:
        logger.error(f"Error creating category: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/categories", response_model=list[CategoryResponse])
async def list_categories(db=Depends(get_db)):
    """List all product categories"""
    service = ProductService(db)
    try:
        categories = await service.list_categories()
        return categories
    except Exception as e:
        logger.error(f"Error listing categories: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list categories")


@router.get("/categories/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: str, db=Depends(get_db)):
    """Get category by ID"""
    service = ProductService(db)
    try:
        category = await service.get_category(category_id)
        return category
    except Exception as e:
        logger.error(f"Error getting category: {str(e)}")
        raise HTTPException(status_code=404, detail="Category not found")


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Delete category (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    try:
        await service.delete_category(category_id)
        return {"message": "Category deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting category: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# ==================== PRODUCT ENDPOINTS ====================

@router.post("/products", response_model=ProductResponse, status_code=201)
async def create_product(
    product: ProductCreate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Create a new product (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    try:
        result = await service.create_product(product.dict())
        return result
    except Exception as e:
        logger.error(f"Error creating product: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/products", response_model=PaginatedResponse)
async def search_products(
    query: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    rating_min: Optional[float] = Query(None),
    in_stock_only: bool = Query(False),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db=Depends(get_db)
):
    """Search and filter products with pagination"""
    service = ProductService(db)
    
    filters = {
        "query": query,
        "category_id": category_id,
        "min_price": min_price,
        "max_price": max_price,
        "rating_min": rating_min,
        "in_stock_only": in_stock_only,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "skip": skip,
        "limit": limit
    }
    
    try:
        products, total = await service.search_products(filters)
        
        return {
            "data": products,
            "total": total,
            "skip": skip,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        logger.error(f"Error searching products: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to search products")


@router.get("/products/featured")
async def get_featured_products(
    limit: int = Query(8, ge=1, le=50),
    db=Depends(get_db)
):
    """Get featured products"""
    service = ProductService(db)
    try:
        products = await service.get_featured_products(limit)
        return {"data": products}
    except Exception as e:
        logger.error(f"Error getting featured products: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get featured products")


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db=Depends(get_db)):
    """Get product by ID"""
    service = ProductService(db)
    try:
        product = await service.get_product(product_id)
        return product
    except Exception as e:
        logger.error(f"Error getting product: {str(e)}")
        raise HTTPException(status_code=404, detail="Product not found")


@router.get("/products-by-slug/{slug}", response_model=ProductResponse)
async def get_product_by_slug(slug: str, db=Depends(get_db)):
    """Get product by slug"""
    service = ProductService(db)
    try:
        product = await service.get_product_by_slug(slug)
        return product
    except Exception as e:
        logger.error(f"Error getting product: {str(e)}")
        raise HTTPException(status_code=404, detail="Product not found")


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product: ProductUpdate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Update product (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    try:
        result = await service.update_product(product_id, product.dict())
        return result
    except Exception as e:
        logger.error(f"Error updating product: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Delete product (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = ProductService(db)
    try:
        await service.delete_product(product_id)
        return {"message": "Product deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting product: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# ==================== CART ENDPOINTS ====================

@router.get("/cart", response_model=CartResponse)
async def get_cart(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get user's shopping cart"""
    service = CartService(db)
    try:
        cart = await service.get_or_create_cart(str(current_user._id))
        return cart
    except Exception as e:
        logger.error(f"Error getting cart: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get cart")


@router.post("/cart/add", response_model=CartResponse)
async def add_to_cart(
    item: CartItemRequest,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Add product to cart"""
    service = CartService(db)
    try:
        cart = await service.add_to_cart(
            str(current_user._id),
            item.product_id,
            item.quantity
        )
        return cart
    except Exception as e:
        logger.error(f"Error adding to cart: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/cart/{product_id}")
async def remove_from_cart(
    product_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Remove product from cart"""
    service = CartService(db)
    try:
        await service.remove_from_cart(str(current_user._id), product_id)
        return {"message": "Product removed from cart"}
    except Exception as e:
        logger.error(f"Error removing from cart: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/cart/{product_id}", response_model=CartResponse)
async def update_cart_item(
    product_id: str,
    quantity: int = Query(1, gt=0),
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Update cart item quantity"""
    service = CartService(db)
    try:
        cart = await service.update_cart_item(str(current_user._id), product_id, quantity)
        return cart
    except Exception as e:
        logger.error(f"Error updating cart item: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/cart")
async def clear_cart(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Clear user's cart"""
    service = CartService(db)
    try:
        await service.clear_cart(str(current_user._id))
        return {"message": "Cart cleared"}
    except Exception as e:
        logger.error(f"Error clearing cart: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# ==================== ORDER ENDPOINTS ====================

@router.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(
    order_data: OrderCreate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Create a new order"""
    service = OrderService(db)
    try:
        order = await service.create_order(
            user_id=str(current_user._id),
            items=order_data.items,
            total_amount=order_data.total_amount,
            shipping_address=order_data.shipping_address.dict(),
            payment_method=order_data.payment_method,
            notes=order_data.notes
        )
        
        # Clear cart after order
        cart_service = CartService(db)
        await cart_service.clear_cart(str(current_user._id))
        
        return order
    except Exception as e:
        logger.error(f"Error creating order: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/orders", response_model=dict)
async def get_user_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get user's orders"""
    service = OrderService(db)
    try:
        orders, total = await service.get_user_orders(str(current_user._id), skip, limit)
        return {
            "data": orders,
            "total": total,
            "skip": skip,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        logger.error(f"Error getting orders: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get orders")


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get order details"""
    service = OrderService(db)
    try:
        order = await service.get_order(order_id, str(current_user._id))
        return order
    except Exception as e:
        logger.error(f"Error getting order: {str(e)}")
        raise HTTPException(status_code=404, detail="Order not found")


@router.delete("/orders/{order_id}")
async def cancel_order(
    order_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Cancel order"""
    service = OrderService(db)
    try:
        await service.cancel_order(order_id, str(current_user._id))
        return {"message": "Order cancelled successfully"}
    except Exception as e:
        logger.error(f"Error cancelling order: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status_update: OrderStatusUpdate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Update order status (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = OrderService(db)
    try:
        order = await service.update_order_status(
            order_id,
            status_update.status,
            notes=status_update.notes
        )
        return order
    except Exception as e:
        logger.error(f"Error updating order status: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/admin/orders")
async def get_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get all orders (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = OrderService(db)
    try:
        orders, total = await service.get_all_orders(skip, limit)
        return {
            "data": orders,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error getting all orders: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get orders")


@router.get("/admin/stats")
async def get_order_stats(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get order statistics (Admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = OrderService(db)
    try:
        stats = await service.get_order_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")


# ==================== REVIEW ENDPOINTS ====================

@router.post("/reviews", response_model=ReviewResponse, status_code=201)
async def create_review(
    review: ReviewCreate,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Create a product review"""
    service = ReviewService(db)
    try:
        result = await service.create_review(
            product_id=review.product_id,
            user_id=str(current_user._id),
            rating=review.rating,
            comment=review.comment
        )
        return result
    except Exception as e:
        logger.error(f"Error creating review: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/products/{product_id}/reviews", response_model=dict)
async def get_product_reviews(
    product_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db=Depends(get_db)
):
    """Get reviews for a product"""
    service = ReviewService(db)
    try:
        reviews, total = await service.get_product_reviews(product_id, skip, limit)
        return {
            "data": reviews,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error getting reviews: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get reviews")


@router.delete("/reviews/{review_id}")
async def delete_review(
    review_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Delete review"""
    service = ReviewService(db)
    try:
        await service.delete_review(review_id, str(current_user._id))
        return {"message": "Review deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting review: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# ==================== WISHLIST ENDPOINTS ====================

@router.get("/wishlist", response_model=WishlistResponse)
async def get_wishlist(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get user's wishlist"""
    service = WishlistService(db)
    try:
        wishlist = await service.get_or_create_wishlist(str(current_user._id))
        return wishlist
    except Exception as e:
        logger.error(f"Error getting wishlist: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get wishlist")


@router.post("/wishlist/add")
async def add_to_wishlist(
    request: WishlistAddRequest,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Add product to wishlist"""
    service = WishlistService(db)
    try:
        wishlist = await service.add_to_wishlist(str(current_user._id), request.product_id)
        return wishlist
    except Exception as e:
        logger.error(f"Error adding to wishlist: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/wishlist/{product_id}")
async def remove_from_wishlist(
    product_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Remove product from wishlist"""
    service = WishlistService(db)
    try:
        await service.remove_from_wishlist(str(current_user._id), product_id)
        return {"message": "Product removed from wishlist"}
    except Exception as e:
        logger.error(f"Error removing from wishlist: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
