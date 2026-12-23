
from fastapi import APIRouter, Depends, Query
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
    tags=["Sales Analytics"]
)


# 1. Overall sales summary
@router.get("/summary", response_model=SalesSummaryResponse)
def get_sales_summary(cursor=Depends(get_db)):

    query = """
        SELECT
            COUNT(order_id) AS total_orders,
            SUM(quantity) AS total_units_sold,
            SUM(quantity * unit_price) AS total_revenue,
            ROUND(
                SUM(quantity * unit_price) / COUNT(order_id), 2
            ) AS average_order_value
        FROM sales_analysis
    """

    cursor.execute(query)
    return cursor.fetchone()


# 2. Sales analysis by category
@router.get("/category-analysis", response_model=list[CategoryAnalysisResponse])
def get_category_analysis(cursor=Depends(get_db)):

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
    return cursor.fetchall()


# 3. Top-performing product
@router.get("/top-product", response_model=TopProductResponse)
def get_top_product(cursor=Depends(get_db)):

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


# 4. Sales analysis by region
@router.get("/region", response_model=RegionAnalysisResponse)
def get_region_analysis(
    region: str = Query(..., min_length=2, max_length=50),
    cursor=Depends(get_db)
):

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

    if not result:
        from fastapi import HTTPException

        raise HTTPException(
           status_code=404,
           detail=f"No sales found for region: {region}"
    )

    return result


# 5. Sales analysis by product
@router.get("/product", response_model=ProductAnalysisResponse)
def get_product_analysis(
    product: str = Query(..., min_length=2, max_length=100),
    cursor=Depends(get_db)
):

    query = """
        SELECT
            product,
            COUNT(order_id) AS total_orders,
            SUM(quantity) AS total_units_sold,
            SUM(quantity * unit_price) AS total_revenue
        FROM sales_analysis
        WHERE product = %s
        GROUP BY product
    """

    cursor.execute(query, (product,))
    result = cursor.fetchone()

    if not result:
       from fastapi import HTTPException

       raise HTTPException(
          status_code=404,
          detail=f"No sales found for product: {product}"
    )

    return result
