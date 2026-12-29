
from fastapi import APIRouter, Depends, Request, HTTPException

from app.limiter import limiter
from app.database import get_db

from app.schemas.sales import (
    SalesSummaryResponse,
    CategoryAnalysisResponse,
    TopProductResponse
)


# Public, read-only dashboard endpoints
router = APIRouter(
    prefix="/api/dashboard",
    tags=["Public Dashboard"]
)


# 1. Overall sales summary
@router.get(
    "/summary",
    response_model=SalesSummaryResponse,
    summary="Get Dashboard Sales Summary"
)
@limiter.limit("30 per minute")
def dashboard_summary(
    request: Request,
    cursor=Depends(get_db)
):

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


# 2. Revenue by category
@router.get(
    "/category-analysis",
    response_model=list[CategoryAnalysisResponse],
    summary="Get Dashboard Category Analysis"
)
@limiter.limit("30 per minute")
def dashboard_category_analysis(
    request: Request,
    cursor=Depends(get_db)
):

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
# 3. Top performing product
@router.get(
    "/top-product",
    response_model=TopProductResponse,
    summary="Get Dashboard Top Performing Product"
)
@limiter.limit("30 per minute")
def dashboard_top_product(
    request: Request,
    cursor=Depends(get_db)
):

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

    return cursor.fetchone()