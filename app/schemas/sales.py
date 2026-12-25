
from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import date


# Individual sales record
class SalesResponse(BaseModel):
    order_id: int = Field(gt=0)
    customer_name: str = Field(min_length=2, max_length=100)
    product: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=50)
    region: str = Field(min_length=2, max_length=50)
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    order_date: date

# Paginated sales response
class PaginatedSalesResponse(BaseModel):
    skip: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)
    records: list[SalesResponse]


# Filtered sales response
class FilteredSalesResponse(BaseModel):
    total_records: int = Field(ge=0)
    records: list[SalesResponse]


# Date-range sales response
class DateRangeSalesResponse(BaseModel):
    start_date: date
    end_date: date
    total_records: int = Field(ge=0)
    records: list[SalesResponse]
    
# Overall sales summary
class SalesSummaryResponse(BaseModel):
    total_orders: int = Field(ge=0)
    total_units_sold: int = Field(ge=0)
    total_revenue: Decimal = Field(ge=0)
    average_order_value: Decimal = Field(ge=0)


# Category-wise sales analysis
class CategoryAnalysisResponse(BaseModel):
    category: str = Field(min_length=2, max_length=50)
    total_revenue: Decimal = Field(ge=0)
    total_units_sold: int = Field(ge=0)
    total_orders: int = Field(ge=0)


# Top-performing product
class TopProductResponse(BaseModel):
    product: str = Field(min_length=2, max_length=100)
    total_revenue: Decimal = Field(ge=0)


# Region-wise sales analysis
class RegionAnalysisResponse(BaseModel):
    region: str = Field(min_length=2, max_length=50)
    total_orders: int = Field(ge=0)
    total_units_sold: int = Field(ge=0)
    total_revenue: Decimal = Field(ge=0)


# Product-wise sales analysis
class ProductAnalysisResponse(BaseModel):
    product: str = Field(min_length=2, max_length=100)
    total_orders: int = Field(ge=0)
    total_units_sold: int = Field(ge=0)
    total_revenue: Decimal = Field(ge=0)