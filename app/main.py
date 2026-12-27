from app.limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
import time
from app.logger import logger
from fastapi import FastAPI
from app.routes import sales, analytics
from app.config import settings
from app.database import get_connection
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi.middleware import SlowAPIMiddleware
from fastapi import HTTPException


# Create FastAPI application
app = FastAPI(
    title="Sales Analytics API",
    description="""
    ## Sales Analytics API

    A REST API built using FastAPI and MySQL.

    ### Features

    - Retrieve sales records.
    - Filter and paginate sales data.
    - Analyze sales by category.
    - Analyze sales by region.
    - Analyze sales by product.
    - Generate overall sales summaries.
    - Handle database errors safely.

    ### Technology Stack

    - Python
    - FastAPI
    - MySQL
    - Pydantic
    """,
    version="1.0.0",
    debug=settings.DEBUG,
    contact={
        "name": "Sugam Joshi",
        "url": "https://github.com/sugamjoshi87-web"
    }
)

# Register rate limiter
app.state.limiter = limiter

# Register rate limit exception handler
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

# Activate rate limiting middleware
app.add_middleware(SlowAPIMiddleware)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error(
        "Unhandled exception at %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__)
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred"
        }
    )

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.ALLOWED_ORIGINS.split(",")
    ],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["X-API-Key", "Content-Type"],
)

@app.middleware("http")
async def log_requests(request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        logger.info(
            "%s %s - Status: %s - Time: %.4f seconds",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )
        if process_time > 1.0:
            logger.warning(
            "Slow request detected: %s %s - Time: %.4f seconds",
            request.method,
            request.url.path,
            process_time
        )
      
        return response

    except Exception:
        logger.exception(
            "Request failed: %s %s",
            request.method,
            request.url.path
        )
        raise

# Register routers
app.include_router(sales.router)
app.include_router(analytics.router)


# Home endpoint
@app.get(
    "/",
    summary="API Welcome",
    description="Returns a welcome message and confirms that the Sales Analytics API is running.",
    responses={
        200: {
            "description": "API welcome message returned successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Welcome to Sales Analytics API!",
                        "status": "API is running successfully"
                    }
                }
            }
        }
    }
)
def home():
    return {
        "message": "Welcome to Sales Analytics API!",
        "status": "API is running successfully"
    }

# Health endpoint
@app.get(
    "/health",
    summary="Health Check",
    description="Checks whether the Sales Analytics API  and its database connection are available.",
    responses={
        200: {
            "description": "API health status returned successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "database": "connected"
                    }
                }
            }
        }
    }
)
def health():

    connection = None

    try:
        connection = get_connection()

        connection.ping(
            reconnect=False,
            attempts=1,
            delay=0
        )

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        logger.exception("Health check failed: database unavailable")

        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )

    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                logger.exception("Failed to close health check connection")

