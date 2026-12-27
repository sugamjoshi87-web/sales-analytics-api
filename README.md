# Sales Analytics API

A RESTful API built with **FastAPI** and **MySQL** to retrieve, filter, and analyze sales data.

This project provides endpoints for sales records, pagination, filtering, date-range queries, and business analytics. It also includes API key authentication, rate limiting, application logging, database health monitoring, and automated testing.

## Features

- Retrieve all sales records.
- Paginate sales data.
- Filter records by region and product category.
- Retrieve sales within a specified date range.
- Generate overall sales summaries.
- Analyze sales by category, region, and product.
- Identify the top-performing product.
- API key authentication.
- Request rate limiting.
- Configurable CORS.
- Environment-based configuration.
- Rotating application logs.
- Global exception handling.
- Database connectivity health checks.
- Automated testing with Pytest.

## Technology Stack

- **Language:** Python
- **Framework:** FastAPI
- **Database:** MySQL
- **Database Connector:** MySQL Connector/Python
- **Data Validation:** Pydantic
- **Configuration:** Pydantic Settings
- **Authentication:** API Key
- **Rate Limiting:** SlowAPI
- **ASGI Server:** Uvicorn
- **Testing:** Pytest

## Project Structure

sales-analytics-api/
│
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── analytics.py
│   │   └── sales.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── sales.py
│   │
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── limiter.py
│   ├── logger.py
│   └── main.py
│
├── tests/
│   └── test_main.py
│
├── logs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/sugamjoshi87-web/sales-analytics-api.git

cd sales-analytics-api
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure the following variables:

```env
APP_ENV=development
DEBUG=False

DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=learning_db

API_KEY=your_generated_api_key

ALLOWED_ORIGINS=http://localhost:3000
```

Replace the placeholder values with your own configuration.

**Important:** Never commit your actual `.env` file or expose database credentials and API keys.

### 5. Prepare the Database

Create a MySQL database named `learning_db` and configure the `sales_analysis` table with the columns required by the application.

Make sure your MySQL server is running before starting the API.

### 6. Run the Application

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI automatically generates interactive API documentation.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

Base path: `/database/sales`

All sales and analytics endpoints require API key authentication.

### Public Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | API and database health check |

### Sales Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/database/sales/` | Retrieve all sales records |
| GET | `/database/sales/paginated` | Retrieve paginated sales records |
| GET | `/database/sales/filter` | Filter records by region or category |
| GET | `/database/sales/date-range` | Retrieve sales within a date range |

### Analytics Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/database/sales/summary` | Overall sales summary |
| GET | `/database/sales/category-analysis` | Category-wise sales analysis |
| GET | `/database/sales/top-product` | Top-performing product |
| GET | `/database/sales/region` | Region-wise sales analysis |
| GET | `/database/sales/product` | Product-wise sales analysis |

## Authentication

Protected endpoints require an API key in the request header.

```http
X-API-Key: your_generated_api_key
```

Example using curl:

```bash
curl -H "X-API-Key: your_generated_api_key" \
http://127.0.0.1:8000/database/sales/
```

Requests with a missing or invalid API key return `401 Unauthorized`.

## Query Parameters

### Pagination

Endpoint:

`GET /database/sales/paginated`

| Parameter | Default | Description |
|---|---|---|
| skip | 0 | Number of records to skip |
| limit | 10 | Number of records per page (maximum 100) |

Example:

```text
/database/sales/paginated?skip=0&limit=10
```

### Filtering

Endpoint:

`GET /database/sales/filter`

Available parameters:

- `region`
- `category`

Example:

```text
/database/sales/filter?region=Mahendranagar&category=Electronics
```

### Date Range

Endpoint:

`GET /database/sales/date-range`

Required parameters:

- `start_date`
- `end_date`

Example:

```text
/database/sales/date-range?start_date=2026-01-01&end_date=2026-06-30
```

The date range cannot exceed 365 days.

### Region Analysis

```text
/database/sales/region?region=Mahendranagar
```

### Product Analysis

```text
/database/sales/product?product=Laptop
```

## Error Handling

The API uses standard HTTP status codes.

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 400 | Invalid request parameters |
| 401 | Missing or invalid API key |
| 404 | Requested sales data not found |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |
| 503 | Database service unavailable |

## Health Monitoring

The `/health` endpoint checks API and MySQL database availability.

Example response:

```json
{
    "status": "healthy",
    "database": "connected"
}
```

If the database is unavailable, the endpoint returns `503 Service Unavailable`.

## Rate Limiting

The API implements request rate limiting using SlowAPI.

The application-level limit is **100 requests per minute per client IP address**.

## Running Tests

Execute the automated test suite:

```bash
python -m pytest -v
```

The project currently has **36 passing automated tests**.

## Future Improvements

- Deploy the API to a cloud hosting platform.
- Add database migration management.
- Introduce CI/CD automation.
- Improve monitoring and observability.
- Expand test coverage.

## Author

**Sugam Joshi**

Computer Engineering Student | Aspiring AI Engineer

- GitHub: [sugamjoshi87-web](https://github.com/sugamjoshi87-web)
- LinkedIn: [Sugam Joshi](https://linkedin.com/in/sugam-joshi)

---

*Built as a practical project to develop skills in backend development, database integration, API design, and software testing.*