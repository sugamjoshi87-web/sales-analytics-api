from app.auth import verify_api_key
from app.limiter import limiter
from fastapi import APIRouter, Depends, Query, HTTPException, Security, Request
from datetime import date
from app.schemas.sales import (
    SalesResponse,
    PaginatedSalesResponse,
    FilteredSalesResponse,
    DateRangeSalesResponse
)
from app.database import get_db

router = APIRouter(
    prefix="/database/sales",
    tags=["Sales"],
    dependencies=[Security(verify_api_key)]
)


# 1. Get all sales records
@router.get(
    "/",
    response_model=list[SalesResponse],
    summary="Get All Sales Records",
    description="Retrieves all sales records from the database, ordered by order ID.",
    responses={
        200: {
            "description": "Sales records retrieved successfully.",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "order_id": 1,
                            "customer_name": "John",
                            "product": "Laptop",
                            "category": "Electronics",
                            "region": "Mahendranagar",
                            "quantity": 2,
                            "unit_price": 80000.00,
                            "order_date": "2026-01-15"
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
def get_all_sales(request: Request, cursor=Depends(get_db)):
    cursor.execute(
        "SELECT * FROM sales_analysis ORDER BY order_id"
    )

    return cursor.fetchall()

# 2. Get paginated sales records
@router.get(
    "/paginated",
    response_model=PaginatedSalesResponse,
    summary="Get Paginated Sales Records",
    description="Retrieves sales records in pages using skip and limit parameters.",
    responses={
        200: {
            "description": "Paginated sales records retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "skip": 0,
                        "limit": 10,
                        "records": [
                            {
                                "order_id": 1,
                                "customer_name": "John",
                                "product": "Laptop",
                                "category": "Electronics",
                                "region": "Mahendranagar",
                                "quantity": 2,
                                "unit_price": 80000.00,
                                "order_date": "2026-01-15"
                            }
                        ]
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
def get_paginated_sales(
    request: Request,
    skip: int = Query(
        0,
        ge=0,
        description="Number of records to skip before returning results.",
        examples=[0]
    ),
    limit: int = Query(
        10,
        ge=1,
        le=100,
        description="Maximum number of records to return per page.",
        examples=[10]
    ),
    cursor=Depends(get_db)
):
    query = """
        SELECT *
        FROM sales_analysis
        ORDER BY order_id
        LIMIT %s OFFSET %s
    """

    cursor.execute(query, (limit, skip))
    records = cursor.fetchall()

    return {
        "skip": skip,
        "limit": limit,
        "records": records
    }

# 3. Filter sales by region and category
@router.get(
    "/filter",
    response_model=FilteredSalesResponse,
    summary="Filter Sales Records",
    description="Filters sales records by region, category, or both.",
    responses={
        200: {
            "description": "Filtered sales records retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "total_records": 2,
                        "records": [
                            {
                                "order_id": 1,
                                "customer_name": "John",
                                "product": "Laptop",
                                "category": "Electronics",
                                "region": "Mahendranagar",
                                "quantity": 2,
                                "unit_price": 80000.00,
                                "order_date": "2026-01-15"
                            }
                        ]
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
def filter_sales(
    request: Request,
    region: str | None = Query(
        None, 
        min_length=2,
        max_length=50,
        description="Filter sales records by region.",
        examples=["Mahendranagar"]
    ),
    category: str | None = Query(
        None,
        min_length=2, 
        max_length=50,
        description="Filter sales records by product category.",
        examples=["Electronics"]
    ),
    cursor=Depends(get_db)
):
    query = "SELECT * FROM sales_analysis WHERE 1=1"
    values = []

    if region:
        query += " AND region = %s"
        values.append(region)

    if category:
        query += " AND category = %s"
        values.append(category)

    query += " ORDER BY order_id"

    cursor.execute(query, tuple(values))
    records = cursor.fetchall()

    return {
        "total_records": len(records),
        "records": records
    }

# 4. Get sales within a date range
@router.get(
    "/date-range",
    response_model=DateRangeSalesResponse,
    summary="Get Sales by Date Range",
    description="Retrieves sales records between the specified start date and end date. The date range cannot exceed 365 days.",
    responses={
        200: {
            "description": "Sales records retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "start_date": "2026-01-01",
                        "end_date": "2026-06-30",
                        "total_records": 2,
                        "records": [
                            {
                                "order_id": 1,
                                "customer_name": "John",
                                "product": "Laptop",
                                "category": "Electronics",
                                "region": "Mahendranagar",
                                "quantity": 2,
                                "unit_price": 80000.00,
                                "order_date": "2026-01-15"
                            }
                        ]
                    }
                }
            }
        },
        400: {
            "description": "Invalid date range."
        },
        503: {
            "description": "Database service is unavailable."
        }
    }
)
@limiter.limit("100 per minute")
def get_sales_by_date_range(
    request: Request,
    start_date: date = Query(
        ...,
        description="Start date for filtering sales records (YYYY-MM-DD).",
        examples=["2026-01-01"]
    ),
    end_date: date = Query(
        ...,
        description="End date for filtering sales records (YYYY-MM-DD). Maximum range: 365 days.",
        examples=["2026-06-30"]
    ),
    cursor=Depends(get_db)
):

    if start_date > end_date:
       raise HTTPException(
         status_code=400,
         detail="Start date cannot be greater than end date"
    )

    if (end_date - start_date).days > 365:
        raise HTTPException(
          status_code=400,
          detail="Date range cannot exceed 365 days"
    )

    query = """
        SELECT *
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
        "records": records
    }
