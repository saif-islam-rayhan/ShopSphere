from datetime import datetime, timedelta
from typing import Dict, Tuple
from fastapi import Request
from app.core.exceptions import RateLimitError


class RateLimiter:
    """
    Simple in-memory rate limiter.
    For production, use Redis-based rate limiting.
    """
    
    def __init__(self):
        self.requests: Dict[str, list] = {}
    
    def get_client_id(self, request: Request) -> str:
        """
        Get unique identifier for client.
        In production, use user_id if authenticated, else IP
        """
        if hasattr(request.state, "user") and request.state.user:
            return f"user_{request.state.user._id}"
        
        client_ip = request.client.host if request.client else "unknown"
        return f"ip_{client_ip}"
    
    def is_allowed(
        self,
        client_id: str,
        max_requests: int = 100,
        window_seconds: int = 60,
    ) -> Tuple[bool, Dict]:
        """
        Check if request is allowed.
        Returns: (is_allowed, info_dict)
        """
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)
        
        if client_id not in self.requests:
            self.requests[client_id] = []
        
        # Clean old requests outside window
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if req_time > window_start
        ]
        
        current_count = len(self.requests[client_id])
        is_allowed = current_count < max_requests
        
        if is_allowed:
            self.requests[client_id].append(now)
        
        return is_allowed, {
            "current": current_count,
            "max": max_requests,
            "window": window_seconds,
        }
    
    def reset(self, client_id: str):
        """Reset rate limit for client"""
        if client_id in self.requests:
            del self.requests[client_id]


# Global rate limiter instance
rate_limiter = RateLimiter()


# Predefined rate limit configs
RATE_LIMITS = {
    "auth_login": {"max_requests": 5, "window_seconds": 300},  # 5 per 5 mins
    "auth_register": {"max_requests": 10, "window_seconds": 3600},  # 10 per hour
    "api_general": {"max_requests": 100, "window_seconds": 60},  # 100 per minute
}


async def check_rate_limit(
    request: Request,
    limit_key: str = "api_general",
) -> Dict:
    """
    Check rate limit and raise exception if exceeded.
    
    Usage in route:
    await check_rate_limit(request, "auth_login")
    """
    client_id = rate_limiter.get_client_id(request)
    config = RATE_LIMITS.get(limit_key, RATE_LIMITS["api_general"])
    
    is_allowed, info = rate_limiter.is_allowed(
        client_id,
        max_requests=config["max_requests"],
        window_seconds=config["window_seconds"],
    )
    
    if not is_allowed:
        raise RateLimitError(
            details={
                "current": info["current"],
                "max": info["max"],
                "window": info["window"],
            }
        )
    
    return info
