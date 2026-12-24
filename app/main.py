import time
from app.logger import logger
from fastapi import FastAPI
from app.routes import sales, analytics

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
    contact={
        "name": "Sugam Joshi",
        "url": "https://github.com/sugamjoshi87-web"
    }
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
    description="Checks whether the Sales Analytics API is running properly.",
    responses={
        200: {
            "description": "API health status returned successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy"
                    }
                }
            }
        }
    }
)
def health():
    return {"status": "healthy"}


# Sample sales data (temporary)
sales_data = [
    {
        "product": "Laptop",
        "category": "Electronics",
        "revenue": 240000
    },
    {
        "product": "Monitor",
        "category": "Electronics",
        "revenue": 60000
    },
    {
        "product": "Desk",
        "category": "Furniture",
        "revenue": 54000
    },
    {
        "product": "Table",
        "category": "Furniture",
        "revenue": 36000
    },
    {
        "product": "Chair",
        "category": "Furniture",
        "revenue": 35000
    }
]


# Sample sales endpoint
@app.get("/sales")
def get_sales():
    return sales_data


# Sample sales summary
@app.get("/sales/summary")
def sales_summary():
    total_revenue = sum(item["revenue"] for item in sales_data)

    return {
        "total_products": len(sales_data),
        "total_revenue": total_revenue
    }


# Sample top product
@app.get("/sales/top-product")
def top_product():
    return max(sales_data, key=lambda item: item["revenue"])


# Database connection test
@app.get("/test-db")
def test_database():
    from app.database import get_connection

    connection = get_connection()

    try:
        return {
            "status": "success",
            "message": "MySQL database connected successfully"
        }

    finally:
        connection.close()
