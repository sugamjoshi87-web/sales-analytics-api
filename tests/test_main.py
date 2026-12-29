import time
from fastapi.testclient import TestClient
from fastapi import FastAPI, HTTPException
from app.main import global_exception_handler
from app.main import app
from app.config import Settings, settings
from app.database import get_db
import app.database as database
import mysql.connector
import pytest
from pydantic import ValidationError
from app.schemas.sales import (
    PaginatedSalesResponse,
    FilteredSalesResponse,
    DateRangeSalesResponse
)
from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
import asyncio
from unittest.mock import Mock
from starlette.responses import Response

# Client with a valid API key for existing endpoint tests
client = TestClient(
    app,
    headers={"X-API-Key": settings.API_KEY}
)

# Client without an API key for authentication tests
unauthenticated_client = TestClient(app)


# Test the home endpoint
def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

    assert "Sales Analytics API" in response.text
    assert "What this API offers" in response.text
    assert "Swagger Documentation" in response.text
    assert "Health Check" in response.text
    assert "GitHub Repository" in response.text


# Test health endpoint
def test_health():
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "database": "connected"
    }

# Fake database cursor for testing
class FakeCursor:

    def execute(self, query, values=None):
        self.query = query
        self.query_values = values

    def fetchall(self):

      # Category analysis result
      if "GROUP BY category" in self.query:
        return [
            {
                "category": "Electronics",
                "total_revenue": 100000,
                "total_units_sold": 2,
                "total_orders": 1
            }
        ]

    # Normal sales records
      return [
        {
            "order_id": 1,
            "customer_name": "Test Customer",
            "product": "Laptop",
            "category": "Electronics",
            "region": "Kathmandu",
            "quantity": 2,
            "unit_price": 50000,
            "order_date": "2026-01-01"
        }
    ]

    def fetchone(self):

        # Top-performing product
         if "GROUP BY product" in self.query and "WHERE product" not in self.query:
            return {
            "product": "Laptop",
            "total_revenue": 100000
        }

        # Region analysis
         if "WHERE region = %s" in self.query:

             if self.query_values == ("Unknown Region",):
                return None

             return {
            "region": "Kathmandu",
            "total_orders": 1,
            "total_units_sold": 2,
            "total_revenue": 100000
        }

    # Product analysis
         if "WHERE product = %s" in self.query:

            if self.query_values == ("Unknown Product",):
                return None

            return {
             "product": "Laptop",
            "total_orders": 1,
            "total_units_sold": 2,
            "total_revenue": 100000
        }

    # Overall sales summary
         return {
        "total_orders": 1,
        "total_units_sold": 2,
        "total_revenue": 100000,
        "average_order_value": 100000
    }

    def close(self):
        pass


# Mock database dependency
def override_get_db():
    yield FakeCursor()

app.dependency_overrides[get_db] = override_get_db

# Test getting all sales records
def test_get_all_sales():

    response = client.get("/database/sales/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["product"] == "Laptop"
    assert data[0]["region"] == "Kathmandu"
    assert data[0]["quantity"] == 2

# Test overall sales summary
def test_sales_summary():

    response = client.get("/database/sales/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_orders"] == 1
    assert data["total_units_sold"] == 2
    assert float(data["total_revenue"]) == 100000
    assert float(data["average_order_value"]) == 100000

# Test category-wise sales analysis
def test_category_analysis():

    response = client.get("/database/sales/category-analysis")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["category"] == "Electronics"
    assert float(data[0]["total_revenue"]) == 100000
    assert data[0]["total_units_sold"] == 2
    assert data[0]["total_orders"] == 1

# Test top-performing product
def test_top_product():

    response = client.get("/database/sales/top-product")

    assert response.status_code == 200

    data = response.json()

    assert data["product"] == "Laptop"
    assert float(data["total_revenue"]) == 100000

# Test region-wise sales analysis
def test_region_analysis():

    response = client.get(
        "/database/sales/region",
        params={"region": "Kathmandu"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["region"] == "Kathmandu"
    assert data["total_orders"] == 1
    assert data["total_units_sold"] == 2
    assert float(data["total_revenue"]) == 100000

# Test product-wise sales analysis
def test_product_analysis():

    response = client.get(
        "/database/sales/product",
        params={"product": "Laptop"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product"] == "Laptop"
    assert data["total_orders"] == 1
    assert data["total_units_sold"] == 2
    assert float(data["total_revenue"]) == 100000

# Test product not found
def test_product_not_found():

    response = client.get(
        "/database/sales/product",
        params={"product": "Unknown Product"}
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "No sales found for product: Unknown Product"
    }

# Test region not found
def test_region_not_found():

    response = client.get(
        "/database/sales/region",
        params={"region": "Unknown Region"}
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "No sales found for region: Unknown Region"
    }

# Test database connection failure
def test_database_unavailable(monkeypatch):

    # Temporarily remove the mock database dependency
    app.dependency_overrides.pop(get_db)

    # Simulate a MySQL connection failure
    def mock_connection_failure():
        raise mysql.connector.Error("Database connection failed")

    monkeypatch.setattr(
        database,
        "get_connection",
        mock_connection_failure
    )

    try:
        response = client.get("/database/sales/")

        assert response.status_code == 503
        assert response.json() == {
            "detail": "Database service is currently unavailable"
        }

    finally:
        # Restore the mock database dependency
        app.dependency_overrides[get_db] = override_get_db

# Test connection cleanup when cursor creation fails
def test_cursor_creation_failure(monkeypatch):

    class FakeConnection:

        closed = False

        def cursor(self, dictionary=False):
            raise mysql.connector.Error("Cursor creation failed")

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        database,
        "get_connection",
        lambda: fake_connection
    )

    dependency = database.get_db()

    with pytest.raises(HTTPException) as exc_info:
        next(dependency)

    assert exc_info.value.status_code == 503
    assert fake_connection.closed is True

# Test connection cleanup when a database query fails
def test_query_failure_cleanup(monkeypatch):

    class FakeCursor:

        closed = False

        def close(self):
            self.closed = True

    class FakeConnection:

        closed = False

        def cursor(self, dictionary=False):
            return fake_cursor

        def close(self):
            self.closed = True

    fake_cursor = FakeCursor()
    fake_connection = FakeConnection()

    monkeypatch.setattr(
        database,
        "get_connection",
        lambda: fake_connection
    )

    dependency = database.get_db()

    # Start the database dependency
    cursor = next(dependency)

    assert cursor is fake_cursor

    # Simulate a MySQL query failure
    with pytest.raises(HTTPException) as exc_info:
        dependency.throw(
            mysql.connector.Error("Query execution failed")
        )

    assert exc_info.value.status_code == 503
    assert fake_cursor.closed is True
    assert fake_connection.closed is True


# Test connection cleanup when cursor closing fails
def test_cursor_close_failure_still_closes_connection(monkeypatch):

    class FakeCursor:

        def close(self):
            raise mysql.connector.Error("Cursor close failed")

    class FakeConnection:

        closed = False

        def cursor(self, dictionary=False):
            return fake_cursor

        def close(self):
            self.closed = True

    fake_cursor = FakeCursor()
    fake_connection = FakeConnection()

    monkeypatch.setattr(
        database,
        "get_connection",
        lambda: fake_connection
    )

    dependency = database.get_db()

    # Start the database dependency
    next(dependency)

    # Trigger cleanup
    dependency.close()

    # Verify connection cleanup still happens
    assert fake_connection.closed is True


# Test database connection closing failure
def test_connection_close_failure(monkeypatch):

    class FakeCursor:

        closed = False

        def close(self):
            self.closed = True

    class FakeConnection:

        def cursor(self, dictionary=False):
            return fake_cursor

        def close(self):
            raise mysql.connector.Error("Connection close failed")

    fake_cursor = FakeCursor()
    fake_connection = FakeConnection()

    monkeypatch.setattr(
        database,
        "get_connection",
        lambda: fake_connection
    )

    dependency = database.get_db()

    next(dependency)

    # Cleanup should not propagate the closing error
    dependency.close()

    assert fake_cursor.closed is True


# Test missing database configuration
def test_missing_database_configuration(monkeypatch):

    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.delenv("DB_USER", raising=False)
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    monkeypatch.delenv("DB_NAME", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)



# Test database connection uses centralized settings
def test_database_connection_uses_settings(monkeypatch):

    expected_connection = object()
    captured_config = {}

    def mock_connect(**kwargs):
        captured_config.update(kwargs)
        return expected_connection

    monkeypatch.setattr(
        database.mysql.connector,
        "connect",
        mock_connect
    )

    connection = database.get_connection()

    assert connection is expected_connection

    assert captured_config == {
        "host": database.settings.DB_HOST,
        "port": database.settings.DB_PORT,
        "user": database.settings.DB_USER,
        "password": database.settings.DB_PASSWORD,
        "database": database.settings.DB_NAME,
        "connection_timeout": 15,
        "ssl_disabled": False,
        "ssl_verify_cert": database.settings.DB_SSL_VERIFY,
        "ssl_verify_identity": database.settings.DB_SSL_VERIFY,
        "ssl_ca": database.settings.DB_SSL_CA
    }


# Test API key shorter than 32 characters is rejected
def test_short_api_key_rejected():

    with pytest.raises(ValidationError):
        Settings(
            API_KEY="short-key",
            DB_HOST="localhost",
            DB_USER="test",
            DB_PASSWORD="test",
            DB_NAME="test"
        )


# Test valid API key length is accepted
def test_valid_api_key_length():

    test_settings = Settings(
        API_KEY="a" * 32,
        DB_HOST="localhost",
        DB_USER="test",
        DB_PASSWORD="test",
        DB_NAME="test"
    )

    assert len(test_settings.API_KEY) == 32

# Test pagination schema validation
def test_invalid_pagination():

    with pytest.raises(ValidationError):
        PaginatedSalesResponse(
            skip=-1,
            limit=10,
            records=[]
        )

    with pytest.raises(ValidationError):
        PaginatedSalesResponse(
            skip=0,
            limit=101,
            records=[]
        )


# Test filtered sales record count validation
def test_invalid_filtered_record_count():

    with pytest.raises(ValidationError):
        FilteredSalesResponse(
            total_records=-1,
            records=[]
        )


# Test date-range sales record count validation
def test_invalid_date_range_record_count():

    with pytest.raises(ValidationError):
        DateRangeSalesResponse(
            start_date="2026-01-01",
            end_date="2026-06-30",
            total_records=-1,
            records=[]
        )

# Test production rejects debug mode
def test_production_rejects_debug_mode():

    with pytest.raises(ValidationError):
        Settings(
            APP_ENV="production",
            DEBUG=True,
            DB_HOST="localhost",
            DB_USER="test",
            DB_PASSWORD="test",
            DB_NAME="test"
        )


# Test production accepts debug disabled
def test_production_accepts_debug_disabled():

    settings = Settings(
        APP_ENV="production",
        DEBUG=False,
        DB_HOST="localhost",
        DB_USER="test",
        DB_PASSWORD="test",
        DB_NAME="test"
    )

    assert settings.APP_ENV == "production"
    assert settings.DEBUG is False


# Test development configuration
def test_development_configuration():

    settings = Settings(
        APP_ENV="development",
        DEBUG=True,
        DB_HOST="localhost",
        DB_USER="test",
        DB_PASSWORD="test",
        DB_NAME="test"
    )

    assert settings.APP_ENV == "development"
    assert settings.DEBUG is True

# Test valid API key
def test_valid_api_key():
    response = client.get("/database/sales/summary")

    assert response.status_code == 200


# Test missing API key
def test_missing_api_key():
    response = unauthenticated_client.get(
        "/database/sales/summary"
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key"


# Test invalid API key
def test_invalid_api_key():
    invalid_client = TestClient(
        app,
        headers={"X-API-Key": "wrong-api-key"}
    )

    response = invalid_client.get(
        "/database/sales/summary"
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key"

# Test home endpoint is publicly accessible
def test_home_without_api_key():
    response = unauthenticated_client.get("/")

    assert response.status_code == 200


# Test health endpoint is publicly accessible
def test_health_without_api_key():
    response = unauthenticated_client.get("/health")

    assert response.status_code == 200

# Test CORS allows the configured frontend origin
def test_cors_allows_configured_origin():
    response = unauthenticated_client.options(
        "/database/sales/summary",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "x-api-key"
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:3000"
    )


# Test CORS rejects an unapproved frontend origin
def test_cors_rejects_unapproved_origin():
    response = unauthenticated_client.options(
        "/database/sales/summary",
        headers={
            "Origin": "https://unapproved-example.com",
            "Access-Control-Request-Method": "GET"
        }
    )

    assert response.status_code == 400

def test_global_exception_handler():

    test_app = FastAPI()
    test_app.add_exception_handler(
        Exception,
        global_exception_handler
    )

    @test_app.get("/trigger-error")
    def trigger_error():
        raise RuntimeError("Sensitive internal error")

    test_client = TestClient(
        test_app,
        raise_server_exceptions=False
    )

    response = test_client.get("/trigger-error")

    assert response.status_code == 500

    assert response.json() == {
        "detail": "An unexpected server error occurred"
    }

    assert "Sensitive internal error" not in response.text

def test_rate_limiting():

    test_limiter = Limiter(
        key_func=get_remote_address,
        application_limits=["2 per minute"]
    )

    test_app = FastAPI()

    test_app.state.limiter = test_limiter

    test_app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler
    )

    test_app.add_middleware(SlowAPIMiddleware)

    @test_app.get("/limited")
    def limited_endpoint(request: Request):
        return {"message": "Request successful"}

    test_client = TestClient(test_app)

    # First request
    response1 = test_client.get("/limited")
    assert response1.status_code == 200

    # Second request
    response2 = test_client.get("/limited")
    assert response2.status_code == 200

    # Third request should be blocked
    response3 = test_client.get("/limited")
    assert response3.status_code == 429

# Test slow request warning
def test_slow_request_warning(monkeypatch):

    import app.main as main

    # Simulate a request taking 1.5 seconds
    timestamps = iter([0.0, 1.5])

    monkeypatch.setattr(
        main.time,
        "perf_counter",
        lambda: next(timestamps)
    )

    # Mock the logger warning method
    warning_mock = Mock()

    monkeypatch.setattr(
        main.logger,
        "warning",
        warning_mock
    )

    # Create a mock HTTP request
    request = Request({
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/test",
        "raw_path": b"/test",
        "query_string": b"",
        "headers": [],
        "client": ("testclient", 123),
        "server": ("testserver", 80)
    })

    # Simulate a successful response
    async def call_next(request):
        return Response("OK", status_code=200)

    response = asyncio.run(
        main.log_requests(request, call_next)
    )

    assert response.status_code == 200

    warning_mock.assert_called_once()

    assert "Slow request detected" in (
        warning_mock.call_args.args[0]
    )

# Test multiple allowed CORS origins
def test_multiple_cors_origins():

    test_settings = Settings(
        API_KEY="a" * 32,
        ALLOWED_ORIGINS=(
            "http://localhost:3000,"
            "https://example.com"
        ),
        DB_HOST="localhost",
        DB_USER="test",
        DB_PASSWORD="test",
        DB_NAME="test"
    )

    origins = [
        origin.strip()
        for origin in test_settings.ALLOWED_ORIGINS.split(",")
    ]

    assert origins == [
        "http://localhost:3000",
        "https://example.com"
    ]


# Test public dashboard summary without API key
def test_dashboard_summary_public():

    response = unauthenticated_client.get(
        "/api/dashboard/summary"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_orders"] == 1
    assert data["total_units_sold"] == 2
    assert float(data["total_revenue"]) == 100000
    assert float(data["average_order_value"]) == 100000


# Test public dashboard category analysis without API key
def test_dashboard_category_analysis_public():

    response = unauthenticated_client.get(
        "/api/dashboard/category-analysis"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["category"] == "Electronics"
    assert float(data[0]["total_revenue"]) == 100000


# Test public dashboard top product without API key
def test_dashboard_top_product_public():

    response = unauthenticated_client.get(
        "/api/dashboard/top-product"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product"] == "Laptop"
    assert float(data["total_revenue"]) == 100000
