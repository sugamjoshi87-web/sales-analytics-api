
from fastapi import FastAPI
from app.routes import sales, analytics

# Create FastAPI application
app = FastAPI(
    title="Sales Analytics API",
    description="An API for analyzing sales data",
    version="1.0.0"
)


# Register routers
app.include_router(sales.router)
app.include_router(analytics.router)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Sales Analytics API!",
        "status": "API is running successfully"
    }


# Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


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
