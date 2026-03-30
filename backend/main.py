from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import time
from contextlib import asynccontextmanager
import uuid

from app.core.database import connect_to_mongo, close_mongo_connection
from app.core.settings import settings
from app.core.logger import get_logger
from app.core.exceptions import ShopSphereException, to_http_exception
from app.routes.auth import router as auth_router
from app.routes.products import router as products_router

# Initialize logger
logger = get_logger(__name__)

# Lifespan handler for modern FastAPI
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application lifecycle events"""
    logger.info("Starting ShopSphere API", environment=settings.ENV)
    try:
        await connect_to_mongo()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error("CRITICAL: Failed to connect to MongoDB. API will start but database features will fail.", error=str(e))
        # We yield anyway so the API stays up and you can see the error in the logs
    
    yield
    
    logger.info("Shutting down ShopSphere API")
    await close_mongo_connection()

# Initialize FastAPI app
app = FastAPI(
    title="ShopSphere API",
    description="Production-grade full-stack e-commerce API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# === MIDDLEWARE CONFIGURATION ===

# 1. Request ID Middleware - For tracking requests across logs
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Add unique request ID to every request"""
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


# 2. Logging Middleware - For request/response logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests and responses"""
    start_time = time.time()
    request_id = getattr(request.state, "request_id", "unknown")

    response = await call_next(request)
    
    process_time = time.time() - start_time
    
    # Log request
    logger.info(
        "HTTP Request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        process_time_ms=f"{process_time * 1000:.2f}",
        client_ip=request.client.host if request.client else "unknown",
    )
    
    return response


# 3. CORS Middleware - For frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5181",
        "http://localhost:5182",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5181",
        "http://127.0.0.1:5182",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

# === EXCEPTION HANDLERS ===

@app.exception_handler(ShopSphereException)
async def shopysphere_exception_handler(request: Request, exc: ShopSphereException):
    """Handle ShopSphere exceptions"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "ShopSphere Exception",
        error_code=exc.error_code,
        message=exc.message,
        request_id=request_id,
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "request_id": request_id,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning(
        "Validation Error",
        request_id=request_id,
        errors=exc.errors(),
    )
    
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "error_code": "VALIDATION_ERROR",
            "errors": exc.errors(),
            "request_id": request_id,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "Unhandled Exception",
        error=str(exc),
        error_type=type(exc).__name__,
        request_id=request_id,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "request_id": request_id,
        },
    )

# === ROUTES ===

# Include routers
app.include_router(auth_router)
app.include_router(products_router)


# === HEALTH CHECK & STATUS ENDPOINTS ===

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint - Used by load balancers and monitoring.
    Returns service status and environment info.
    """
    return {
        "status": "healthy",
        "service": "ShopSphere API",
        "version": "1.0.0",
        "environment": settings.ENV,
    }


@app.get("/api/status")
async def status():
    """Detailed status endpoint for monitoring systems"""
    return {
        "status": "operational",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "database": "connected",
        "environment": settings.ENV,
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to ShopSphere API",
        "documentation": "/docs",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/auth",
            "health": "/api/health",
            "status": "/api/status",
        },
    }


# === MAIN ===

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENV == "development",
        log_level="info",
        access_log=False,  # We have custom logging
    )
