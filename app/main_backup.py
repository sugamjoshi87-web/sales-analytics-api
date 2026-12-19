
from app.database import get_connection
from fastapi import FastAPI, Query, HTTPException
from datetime import date


# Create FastAPI application
app = FastAPI(
    title="Sales Analytics API",
    description="An API for analyzing sales data",
    version="1.0.0"
)

# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Sales Analytics API!",
        "status": "API is running successfully"
    }

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }



# Sample sales data
sales_data = [
    {"product": "Laptop", "category": "Electronics", "revenue": 240000},
    {"product": "Monitor", "category": "Electronics", "revenue": 60000},
    {"product": "Desk", "category": "Furniture", "revenue": 54000},
    {"product": "Table", "category": "Furniture", "revenue": 36000},
    {"product": "Chair", "category": "Furniture", "revenue": 35000}
]

# Get all sales records
@app.get("/sales")
def get_sales():
    return sales_data



# Calculate total revenue
@app.get("/sales/summary")
def sales_summary():
    total_revenue = sum(
        sale["revenue"] for sale in sales_data
    )

    total_products = len(sales_data)

    return {
        "total_revenue": total_revenue,
        "total_products": total_products
    }




# Find the top-selling product
@app.get("/sales/top-product")
def top_product():
    highest_product = max(
        sales_data,
        key=lambda sale: sale["revenue"]
    )

    return highest_product


# Test MySQL database connection
@app.get("/test-db")
def test_database():
    try:
        connection = get_connection()

        if connection.is_connected():
            connection.close()
            return {
                "status": "success",
                "message": "Connected to MySQL successfully!"
            }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }



# Get sales records from MySQL
@app.get("/database/sales")
def get_database_sales():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                order_id,
                customer_name,
                product,
                category,
                region,
                quantity,
                unit_price,
                order_date,
                (quantity * unit_price) AS revenue
            FROM sales_analysis
        """

        cursor.execute(query)
        records = cursor.fetchall()

        return records

    finally:
        cursor.close()
        connection.close()



# Calculate sales summary from MySQL
@app.get("/database/sales/summary")
def database_sales_summary():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                COUNT(order_id) AS total_orders,
                SUM(quantity) AS total_units_sold,
                SUM(quantity * unit_price) AS total_revenue,
                ROUND(
                    SUM(quantity * unit_price) / COUNT(order_id),
                    2
                ) AS average_order_value
            FROM sales_analysis
        """

        cursor.execute(query)
        result = cursor.fetchone()

        return result

    finally:
        cursor.close()
        connection.close()


# Revenue by product category
@app.get("/database/sales/category-analysis")
def category_analysis():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                category,
                SUM(quantity * unit_price) AS total_revenue,
                SUM(quantity) AS total_units_sold,
                COUNT(order_id) AS total_orders
            FROM sales_analysis
            GROUP BY category
            ORDER BY total_revenue DESC
        """

        cursor.execute(query)
        result = cursor.fetchall()

        return result

    finally:
        cursor.close()
        connection.close()



# Top product by revenue
@app.get("/database/sales/top-product")
def database_top_product():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                product,
                category,
                SUM(quantity * unit_price) AS total_revenue
            FROM sales_analysis
            GROUP BY product, category
            ORDER BY total_revenue DESC
            LIMIT 1
        """

        cursor.execute(query)
        result = cursor.fetchone()

        return result

    finally:
        cursor.close()
        connection.close()


# Analyze sales by region
@app.get("/database/sales/region")
def region_analysis(region: str = Query(..., description="Enter a sales region")):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                region,
                COUNT(order_id) AS total_orders,
                SUM(quantity) AS total_units_sold,
                SUM(quantity * unit_price) AS total_revenue
            FROM sales_analysis
            WHERE region = %s
            GROUP BY region
        """

        cursor.execute(query, (region,))
        result = cursor.fetchone()

        if result is None:
            return {"message": "No sales found for this region"}

        return result

    finally:
        cursor.close()
        connection.close()




# Analyze sales by product
@app.get("/database/sales/product")
def product_analysis(product: str = Query(..., description="Enter product name")):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                product,
                category,
                SUM(quantity) AS total_units_sold,
                SUM(quantity * unit_price) AS total_revenue,
                COUNT(order_id) AS total_orders
            FROM sales_analysis
            WHERE product = %s
            GROUP BY product, category
        """

        cursor.execute(query, (product,))
        result = cursor.fetchone()

        if result is None:
            return {"message": "No sales found for this product"}

        return result

    finally:
        cursor.close()
        connection.close()


# Get sales records with pagination
@app.get("/database/sales/paginated")
def get_paginated_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(5, ge=1, le=100)
):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                order_id,
                customer_name,
                product,
                category,
                region,
                quantity,
                unit_price,
                order_date,
                (quantity * unit_price) AS revenue
            FROM sales_analysis
            ORDER BY order_id
            LIMIT %s OFFSET %s
        """

        cursor.execute(query, (limit, skip))
        records = cursor.fetchall()

        return {
            "skip": skip,
            "limit": limit,
            "records_returned": len(records),
            "data": records
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Database error occurred"
        ) from error

    finally:
        cursor.close()
        connection.close()



# Filter sales by region and category
@app.get("/database/sales/filter")
def filter_sales(
    region: str | None = None,
    category: str | None = None
):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                order_id,
                customer_name,
                product,
                category,
                region,
                quantity,
                unit_price,
                (quantity * unit_price) AS revenue
            FROM sales_analysis
            WHERE 1=1
        """

        params = []

        if region:
            query += " AND region = %s"
            params.append(region)

        if category:
            query += " AND category = %s"
            params.append(category)

        cursor.execute(query, params)
        records = cursor.fetchall()

        return {
            "filters": {
                "region": region,
                "category": category
            },
            "total_records": len(records),
            "data": records
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Database error occurred"
        ) from error

    finally:
        cursor.close()
        connection.close()


# Filter sales by date range
@app.get("/database/sales/date-range")
def sales_by_date_range(
    start_date: date,
    end_date: date
):
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                order_id,
                customer_name,
                product,
                category,
                region,
                quantity,
                unit_price,
                order_date,
                (quantity * unit_price) AS revenue
            FROM sales_analysis
            WHERE order_date BETWEEN %s AND %s
            ORDER BY order_date
        """

        cursor.execute(query, (start_date, end_date))
        records = cursor.fetchall()

        return {
            "start_date": start_date,
            "end_date": end_date,
            "total_records": len(records),
            "data": records
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Database error occurred"
        ) from error

    finally:
        cursor.close()
        connection.close()
