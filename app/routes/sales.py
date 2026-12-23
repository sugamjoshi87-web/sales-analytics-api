
from fastapi import APIRouter, Depends, Query, HTTPException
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
    tags=["Sales"]
)


# 1. Get all sales records
@router.get("/", response_model=list[SalesResponse])
def get_all_sales(cursor=Depends(get_db)):
    cursor.execute(
        "SELECT * FROM sales_analysis ORDER BY order_id"
    )

    return cursor.fetchall()


# 2. Get paginated sales records
@router.get("/paginated", response_model=PaginatedSalesResponse)
def get_paginated_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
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
@router.get("/filter", response_model=FilteredSalesResponse)
def filter_sales(
    region: str = None,
    category: str = None,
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
@router.get("/date-range", response_model=DateRangeSalesResponse)
def get_sales_by_date_range(
    start_date: date,
    end_date: date,
    cursor=Depends(get_db)
):
    from fastapi import HTTPException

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
