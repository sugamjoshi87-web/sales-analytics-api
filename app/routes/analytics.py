
from fastapi import APIRouter, Depends, Query, HTTPException, Security, Request
from app.limiter import limiter
from app.auth import verify_api_key
from app.database import get_db
from app.schemas.sales import (
    SalesSummaryResponse,
    CategoryAnalysisResponse,
    TopProductResponse,
    RegionAnalysisResponse,
    ProductAnalysisResponse
)

router = APIRouter(
    prefix="/database/sales",
    tags=["Sales Analytics"],
    dependencies=[Security(verify_api_key)]
)


# 1. Overall sales summary
@router.get(
    "/summary",
    response_model=SalesSummaryResponse,
    summary="Get Overall Sales Summary",
    description="Returns key sales metrics including total orders, units sold, total revenue, and average order value.",
    responses={
        200: {
            "description": "Sales summary retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "total_orders": 15,
                        "total_units_sold": 41,
                        "total_revenue": 462500.00,
                        "average_order_value": 30833.33
                    }
                }
            }
        },
        503: {
            "description": "Database service is unavailable."
        }
    }
)
@limiter.limit("100 per minute")
def get_sales_summary(request: Request, cursor=Depends(get_db)):

    query = """
        SELECT
            COUNT(order_id) AS total_orders,
            COALESCE(SUM(quantity), 0) AS total_units_sold,
            COALESCE(SUM(quantity * unit_price), 0) AS total_revenue,
            COALESCE(
                ROUND(
                    SUM(quantity * unit_price) / COUNT(order_id), 2
                ), 0
            ) AS average_order_value
        FROM sales_analysis
    """

    cursor.execute(query)
    return cursor.fetchone()


# 2. Sales analysis by category
@router.get(
    "/category-analysis",
    response_model=list[CategoryAnalysisResponse],
    summary="Analyze Sales by Category",
    description="Provides category-wise sales performance, including revenue, units sold, and total orders.",
    responses={
        200: {
            "description": "Category-wise sales analysis retrieved successfully.",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "category": "Electronics",
                            "total_revenue": 337500.00,
                            "total_units_sold": 28,
                            "total_orders": 9
                        },
                        {
                            "category": "Furniture",
                            "total_revenue": 125000.00,
                            "total_units_sold": 13,
                            "total_orders": 6
                        }
                    ]
                }
            }
        },
        503: {
            "description": "Database service is unavailable."
        }
    }
)
@limiter.limit("100 per minute")
def get_category_analysis(request: Request, cursor=Depends(get_db)):

    query = """
        SELECT
            category,
            COALESCE(SUM(quantity * unit_price), 0) AS total_revenue,
            COALESCE(SUM(quantity), 0) AS total_units_sold,
            COUNT(order_id) AS total_orders
        FROM sales_analysis
        GROUP BY category
        ORDER BY total_revenue DESC
    """

    cursor.execute(query)
    return cursor.fetchall()


# 3. Top-performing product
@router.get(
    "/top-product",
    response_model=TopProductResponse,
    summary="Get Top-Performing Product",
    description="Identifies the product generating the highest total revenue.",
    responses={
        200: {
            "description": "Top-performing product retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "product": "Laptop",
                        "total_revenue": 160000.00
                    }
                }
            }
        },
        503: {
            "description": "Database service is unavailable."
        },
        404: {
            "description": "No sales records available."
        }
    }
)

@limiter.limit("100 per minute")
def get_top_product(request: Request, cursor=Depends(get_db)):

    query = """
        SELECT
            product,
            SUM(quantity * unit_price) AS total_revenue
        FROM sales_analysis
        GROUP BY product
        ORDER BY total_revenue DESC
        LIMIT 1
    """

    cursor.execute(query)
    result = cursor.fetchone()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No sales records available"
        )

    return result



# 4. Sales analysis by region
@router.get(
    "/region",
    response_model=RegionAnalysisResponse,
    summary="Analyze Sales by Region",
    description="Returns sales performance metrics for a specified region.",
    responses={
        200: {
            "description": "Region sales analysis retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "region": "Mahendranagar",
                        "total_orders": 5,
                        "total_units_sold": 12,
                        "total_revenue": 125000.00
                    }
                }
            }
        },
        404: {
            "description": "No sales found for the specified region."
        },
        503: {
            "description": "Database service is unavailable."
        }
    }
)
@limiter.limit("100 per minute")
def get_region_analysis(request: Request,
    region: str = Query(
        ...,
        min_length=2,
        max_length=50,
        description="Name of the region for which sales performance should be analyzed.",
        examples=["Mahendranagar"]
    ),
    cursor=Depends(get_db)
):
    query = """
        SELECT
            region,
            COUNT(order_id) AS total_orders,
            COALESCE(SUM(quantity), 0) AS total_units_sold,
            COALESCE(SUM(quantity * unit_price), 0)  AS total_revenue
        FROM sales_analysis
        WHERE region = %s
        GROUP BY region
    """

    cursor.execute(query, (region,))
    result = cursor.fetchone()

    if not result:

        raise HTTPException(
           status_code=404,
           detail=f"No sales found for region: {region}"
    )

    return result


# 5. Sales analysis by product
@router.get(
    "/product",
    response_model=ProductAnalysisResponse,
    summary="Analyze Sales by Product",
    description="Returns sales performance metrics for a specified product.",
    responses={
        200: {
            "description": "Product sales analysis retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "product": "Laptop",
                        "total_orders": 3,
                        "total_units_sold": 5,
                        "total_revenue": 160000.00
                    }
                }
            }
        },
        404: {
            "description": "No sales found for the specified product."
        },
        503: {
            "description": "Database service is unavailable."
        }
    }
)
@limiter.limit("100 per minute")
def get_product_analysis(
    request: Request,
    product: str = Query(
        ...,
        min_length=2,
        max_length=100,
        description="Name of the product for which sales performance should be analyzed.",
        examples=["Laptop"]
    ),
    cursor=Depends(get_db)
):

    query = """
        SELECT
            product,
            COUNT(order_id) AS total_orders,
            COALESCE(SUM(quantity), 0) AS total_units_sold,
            COALESCE(SUM(quantity * unit_price), 0)  AS total_revenue
        FROM sales_analysis
        WHERE product = %s
        GROUP BY product
    """

    cursor.execute(query, (product,))
    result = cursor.fetchone()

    if not result:

       raise HTTPException(
          status_code=404,
          detail=f"No sales found for product: {product}"
    )

    return result
