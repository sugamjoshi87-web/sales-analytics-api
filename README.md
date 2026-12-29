# Sales Analytics API & Dashboard

A full-stack sales analytics application built with **Python, FastAPI, HTML, CSS, JavaScript, and TiDB Cloud (MySQL)**.

The project provides REST API endpoints for retrieving, filtering, and analyzing sales data, along with a web-based dashboard for visualizing business performance.

This project demonstrates backend development, database integration, API authentication, rate limiting, frontend development, automated testing, and cloud deployment.

## Live Deployment

- **Live Dashboard:** https://sales-analytics-api-h5uk.onrender.com/dashboard/
- **Live API:** https://sales-analytics-api-h5uk.onrender.com
- **Swagger Documentation:** https://sales-analytics-api-h5uk.onrender.com/docs
- **Health Check:** https://sales-analytics-api-h5uk.onrender.com/health

The application is deployed on Render and connected to a TiDB Cloud database.

*Note: The free Render instance may sleep after inactivity, so the first request can take some time to respond.*

## Features

### Sales API
- Retrieve sales records.
- Paginate sales data.
- Filter records by region and product category.
- Retrieve sales within a specified date range.
- Generate overall sales summaries.
- Analyze sales by category, region, and product.
- Identify the top-performing product.

### Web Dashboard
- Display total revenue, orders, and units sold.
- Show average order value.
- Visualize revenue by category.
- Display the top-performing product.
- Fetch live analytics from the FastAPI backend.

### Security & Backend
- API key authentication for protected endpoints.
- Public, read-only aggregate dashboard endpoints.
- Request rate limiting.
- Configurable CORS.
- Environment-based configuration.
- Rotating application logs.
- Global exception handling.
- Database connectivity health checks.
- SSL-verified database connection.
- Automated testing with Pytest.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | REST API framework |
| HTML5 | Dashboard structure |
| CSS3 | Dashboard styling |
| JavaScript | Frontend API integration |
| TiDB Cloud | Cloud database (MySQL-compatible) |
| MySQL Connector/Python | Database connectivity |
| Pydantic | Data validation |
| Pydantic Settings | Configuration management |
| SlowAPI | Rate limiting |
| Uvicorn | ASGI server |
| Pytest | Automated testing |
| Render | Cloud deployment |
| Git & GitHub | Version control |

## Project Structure

```text
sales-analytics-api/
│
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── analytics.py
│   │   ├── dashboard.py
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
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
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

The application uses a FastAPI backend to serve the dashboard, process API requests, and communicate with the TiDB Cloud database.

```mermaid
flowchart TD
    A["User / Browser"] --> B["Render Hosting"]
    B --> C["FastAPI Application"]
    C --> D["HTML / CSS / JavaScript Dashboard"]
    D --> E["Public Dashboard API"]
    E --> F["TiDB Cloud Database"]
    A --> G["Protected Sales API"]
    G --> H{"API Key Authentication"}
    H -->|Valid| I["Sales & Analytics Routes"]
    H -->|Invalid| J["401 Unauthorized"]
    I --> F
    C --> K["Health Check"]
    K --> F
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

The local application will be available at:

- API: http://127.0.0.1:8000
- Dashboard: http://127.0.0.1:8000/dashboard/
- Swagger UI: http://127.0.0.1:8000/docs

## Dashboard

The web dashboard is built using HTML, CSS, and JavaScript and is served directly by FastAPI.

It fetches aggregate analytics from the public dashboard endpoints and displays the results without exposing the protected sales API key in frontend code.

Dashboard metrics include:

- Total revenue
- Total orders
- Total units sold
- Average order value
- Revenue by category
- Top-performing product

## API Documentation

FastAPI automatically generates interactive API documentation.

**Local documentation:**
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

**Production documentation:**

https://sales-analytics-api-h5uk.onrender.com/docs

Use Swagger UI to explore endpoints, provide your API key where required, and test requests.

## API Endpoints

### Public Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome page |
| GET | `/health` | API and database health check |
| GET | `/api/dashboard/summary` | Public dashboard sales summary |
| GET | `/api/dashboard/category-analysis` | Public category analysis |
| GET | `/api/dashboard/top-product` | Public top-performing product |

The dashboard endpoints provide aggregate, read-only analytics and do not require an API key.

### Protected Sales Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/database/sales/` | Retrieve all sales records |
| GET | `/database/sales/paginated` | Retrieve paginated sales records |
| GET | `/database/sales/filter` | Filter records by region or category |
| GET | `/database/sales/date-range` | Retrieve sales within a date range |

### Protected Analytics Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/database/sales/summary` | Overall sales summary |
| GET | `/database/sales/category-analysis` | Category-wise sales analysis |
| GET | `/database/sales/top-product` | Top-performing product |
| GET | `/database/sales/region` | Region-wise sales analysis |
| GET | `/database/sales/product` | Product-wise sales analysis |

See the live Swagger documentation for available parameters and response details.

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

```json
{
  "status": "healthy",
  "database": "connected"
}
```

### Sales Summary

```json
{
  "total_orders": 15,
  "total_units_sold": 41,
  "total_revenue": "462500.00",
  "average_order_value": "30833.33"
}
```

### Top Performing Product

```json
{
  "product": "Laptop",
  "total_revenue": "240000.00"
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

The application implements request rate limiting using SlowAPI.

- Existing API application-level limit: 100 requests per minute per client IP.
- Public dashboard endpoints: 30 requests per minute per client IP, per endpoint.

## Running Tests

Execute the automated test suite:

```bash
python -m pytest -v
```

**Current test result: 39 passing tests.**

The tests cover API endpoints, authentication, database dependency overrides, validation, and public dashboard access.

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

- GitHub: https://github.com/sugamjoshi87-web
- LinkedIn: https://linkedin.com/in/sugam-joshi

---

*Built