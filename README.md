# Sales Analytics API

A RESTful API built with **FastAPI**, **Python**, and **TiDB Cloud (MySQL)** to retrieve, filter, and analyze sales data.

This project demonstrates backend development, database integration, API authentication, rate limiting, logging, automated testing, and cloud deployment.

## Live Deployment

- **Live API:** https://sales-analytics-api-h5uk.onrender.com
- **Swagger Documentation:** https://sales-analytics-api-h5uk.onrender.com/docs
- **Health Check:** https://sales-analytics-api-h5uk.onrender.com/health

The API is deployed on Render and connected to a TiDB Cloud database.

*Note: The free Render instance may sleep after inactivity, so the first request can take some time to respond.*

## Features

- Retrieve sales records.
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
- Cloud deployment with Render.
- TiDB Cloud database integration.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | REST API framework |
| TiDB Cloud | Cloud database (MySQL-compatible) |
| MySQL Connector/Python | Database connectivity |
| Pydantic | Data validation |
| Pydantic Settings | Configuration management |
| SlowAPI | Rate limiting |
| Uvicorn | ASGI server |
| Pytest | Automated testing |
| Render | Cloud deployment |

## Project Structure

```text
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
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
## System Architecture

The following diagram illustrates how the API, authentication,
application routes, and TiDB Cloud database interact.

```mermaid
flowchart TD
    A["Client / API User"] --> B["Render Cloud Hosting"]
    B --> C["FastAPI Application"]
    C --> D{"API Key Authentication"}
    D -->|Valid key| E["Sales & Analytics Routes"]
    D -->|Invalid key| F["401 Unauthorized"]
    E --> G["Database Connection"]
    G --> H[("TiDB Cloud Database")]
    C --> I["Health Check"]
    I --> H
    C --> J["Logging & Error Handling"]
```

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

Configure your own database credentials and API key.

Important configuration variables include:

```env
APP_ENV=development
DEBUG=False

DB_HOST=your_tidb_host
DB_PORT=4000
DB_USER=your_tidb_username
DB_PASSWORD=your_tidb_password
DB_NAME=learning_db

DB_SSL_VERIFY=True
DB_SSL_CA=

API_KEY=your_secure_api_key_of_at_least_32_characters

ALLOWED_ORIGINS=http://localhost:3000
```

Use your own TiDB Cloud connection details. The database connection uses SSL verification.

**Security:** Never commit your actual `.env` file or expose database credentials and API keys.

### 5. Prepare the Database

Create a TiDB Cloud database and configure the `sales_analysis` table with the columns required by the application.

Make sure your database is accessible and that the connection settings are correct.

### 6. Run the Application

```bash
python -m uvicorn app.main:app --reload
```

The local API will be available at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI automatically generates interactive API documentation.

**Local documentation:**
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

**Production documentation:**

https://sales-analytics-api-h5uk.onrender.com/docs

Use Swagger UI to explore endpoints, provide your API key, and test requests.

## API Endpoints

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

See the live Swagger documentation for the authoritative endpoint paths and available parameters.

## Authentication

Protected endpoints require an API key in the request header.

```http
X-API-Key: your_generated_api_key
```

Example using curl:

```bash
curl -H "X-API-Key: your_generated_api_key" \
https://sales-analytics-api-h5uk.onrender.com/database/sales/
```

Requests with a missing or invalid API key return `401 Unauthorized`.

Never share your actual API key.

## Query Parameters

### Pagination

| Parameter | Default | Description |
|---|---|---|
| skip | 0 | Number of records to skip |
| limit | 10 | Number of records per page (maximum 100) |

Example:

```text
/database/sales/paginated?skip=0&limit=10
```

### Filtering

Available parameters:

- `region`
- `category`

Example:

```text
/database/sales/filter?region=Mahendranagar&category=Electronics
```

### Date Range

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

## Example Production Results

### Health Check

Request:

```http
GET https://sales-analytics-api-h5uk.onrender.com/health
```

Response:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

### Sales Summary

Example production analytics response:

```json
{
  "total_orders": 15,
  "total_units_sold": 41,
  "total_revenue": "462500.00",
  "average_order_value": "30833.33"
}
```

These results were verified against the deployed API and connected database.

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

## Rate Limiting

The API implements request rate limiting using SlowAPI.

The application-level limit is **100 requests per minute per client IP address**.

## Running Tests

Execute the automated test suite:

```bash
python -m pytest -v
```

**Current test result: 36 passing tests.**

## Deployment

The application is deployed using Render.

- Hosting platform: Render
- Database: TiDB Cloud
- Application server: Uvicorn
- Environment: Production

The deployment uses environment variables for secure configuration and SSL verification for database connectivity.

## Future Improvements

- Add database migration management.
- Introduce CI/CD automation.
- Improve monitoring and observability.
- Expand test coverage.
- Add more advanced analytics features.

## Author

**Sugam Joshi**

Computer Engineering Student | Aspiring AI Engineer

- GitHub: [sugamjoshi87-web](https://github.com/sugamjoshi87-web)
- LinkedIn: [Sugam Joshi](https://linkedin.com/in/sugam-joshi)

---

*Built as a practical project to develop skills in backend development, database integration, API design, cloud deployment, and software testing.*