from app.limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
import time
from app.logger import logger
from fastapi import FastAPI
from app.routes import sales, analytics, dashboard
from app.config import settings
from app.database import get_connection
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse
from slowapi.middleware import SlowAPIMiddleware
from fastapi import HTTPException
from pathlib import Path
from fastapi.staticfiles import StaticFiles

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
async def log_requests(
    request: Request,
    call_next
):

    start_time = time.perf_counter()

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

# Register routers
app.include_router(sales.router)
app.include_router(analytics.router)
app.include_router(dashboard.router)

# Serve frontend dashboard
frontend_path = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/dashboard",
    StaticFiles(directory=frontend_path, html=True),
    name="dashboard"
)

# Home endpoint
@app.get(
    "/",
    response_class=HTMLResponse,
    summary="API Welcome",
    description="Professional landing page for the Sales Analytics API."
)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sales Analytics API</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: #0f172a;
                color: #f8fafc;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 30px;
            }

            .container {
                max-width: 850px;
                width: 100%;
            }

            .tag {
                color: #38bdf8;
                font-weight: bold;
                letter-spacing: 2px;
                text-transform: uppercase;
                font-size: 13px;
            }

            h1 {
                font-size: clamp(36px, 6vw, 58px);
                margin: 20px 0;
            }

            .description {
                color: #cbd5e1;
                font-size: 18px;
                line-height: 1.7;
                max-width: 650px;
            }

            .status {
                display: inline-block;
                margin: 25px 0;
                padding: 10px 16px;
                border: 1px solid #166534;
                border-radius: 30px;
                color: #86efac;
                background: #14532d33;
                font-size: 14px;
            }

            h2 {
                margin: 25px 0 15px;
                font-size: 22px;
            }

            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 14px;
            }

            .feature {
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 18px;
                color: #e2e8f0;
            }

            .links {
                display: flex;
                flex-wrap: wrap;
                gap: 14px;
                margin: 30px 0;
            }

            .links a {
                text-decoration: none;
                padding: 13px 20px;
                border-radius: 8px;
                font-weight: bold;
                background: #0284c7;
                color: white;
            }

            .links a.secondary {
                background: #334155;
            }

            .links a:hover {
                opacity: 0.85;
            }

            footer {
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #334155;
                color: #94a3b8;
                font-size: 13px;
                line-height: 1.8;
            }
        </style>
    </head>

    <body>
        <main class="container">

            <div class="tag">Python · FastAPI · TiDB Cloud</div>

            <h1>Sales Analytics API</h1>

            <p class="description">
                A RESTful backend API designed to retrieve, filter,
                and analyze sales data. Explore business insights
                through powerful sales and analytics endpoints.
            </p>

            <div class="status">
                ● API Operational
            </div>

            <h2>What this API offers</h2>

            <section class="features">
                <div class="feature">
                    <strong>Sales Management</strong>
                    <p>Retrieve, paginate, and filter sales records.</p>
                </div>

                <div class="feature">
                    <strong>Business Analytics</strong>
                    <p>Analyze revenue, orders, and average order value.</p>
                </div>

                <div class="feature">
                    <strong>Category & Region Insights</strong>
                    <p>Explore sales performance across categories and regions.</p>
                </div>

                <div class="feature">
                    <strong>Product Analysis</strong>
                    <p>Explore product performance and top-selling products.</p>
                </div>
            </section>

            <h2>Explore the API</h2>

            <div class="links">
                <a href="/docs">Swagger Documentation →</a>
                <a href="/health" class="secondary">Health Check</a>
                <a href="https://github.com/sugamjoshi87-web/sales-analytics-api"
                   class="secondary" target="_blank" rel="noopener noreferrer">
                    GitHub Repository
                </a>
            </div>

            <footer>
                Built by Sugam Joshi · Computer Engineering Student
                <br>
                Powered by FastAPI, Python, TiDB Cloud and Render.
            </footer>

        </main>
    </body>
    </html>
    """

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
        },
        503: { "description": "Database service is unavailable." }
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

