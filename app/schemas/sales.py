
from pydantic import BaseModel
from decimal import Decimal
from datetime import date


# Individual sales record
class SalesResponse(BaseModel):
    order_id: int
    customer_name: str
    product: str
    category: str
    region: str
    quantity: int
    unit_price: Decimal
    order_date: date


# Paginated sales response
class PaginatedSalesResponse(BaseModel):
    skip: int
    limit: int
    records: list[SalesResponse]


# Filtered sales response
class FilteredSalesResponse(BaseModel):
    total_records: int
    records: list[SalesResponse]


# Date-range sales response
class DateRangeSalesResponse(BaseModel):
    start_date: date
    end_date: date
    total_records: int
    records: list[SalesResponse]

# Overall sales summary
class SalesSummaryResponse(BaseModel):
    total_orders: int
    total_units_sold: int
    total_revenue: Decimal
    average_order_value: Decimal

# Category-wise sales analysis
class CategoryAnalysisResponse(BaseModel):
    category: str
    total_revenue: Decimal
    total_units_sold: int
    total_orders: int

# Top-performing product
class TopProductResponse(BaseModel):
    product: str
    total_revenue: Decimal

# Region-wise sales analysis
class RegionAnalysisResponse(BaseModel):
    region: str
    total_orders: int
    total_units_sold: int
    total_revenue: Decimal

# Product-wise sales analysis
class ProductAnalysisResponse(BaseModel):
    product: str
    total_orders: int
    total_units_sold: int
    total_revenue: Decimal