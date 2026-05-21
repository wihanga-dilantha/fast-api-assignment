# Market Data API

A REST API built with FastAPI that fetches stock market data from Alpha Vantage, caches it locally in SQLite, and serves aggregated annual statistics.

## Features

- Fetch monthly stock data from Alpha Vantage API
- Cache data locally in SQLite database
- Calculate annual aggregates (highest price, lowest price, total volume)
- Automatic data fetching when not cached
- Proper error handling and validation
- Clean code organization with separation of concerns

## Requirements

- Python 3.8 or higher
- Alpha Vantage API key (free tier available)

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd market-api
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit the `.env` file and add your Alpha Vantage API key:

```
ALPHA_VANTAGE_API_KEY=your_api_key_here
```

**To get a free API key:**
1. Visit: https://www.alphavantage.co/support/#api-key
2. Fill out the form with role "Student"
3. You'll receive 25 free API requests per day

## Running the Application

### Start the server

```bash
uvicorn app.main:app --reload
```

The API will be available at: `http://localhost:8000`

### Alternative: Run directly with Python

```bash
python -m app.main
```

## API Documentation

Once the server is running, you can access:

- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc

## Usage

### Endpoint

```
GET /symbols/{symbol}/annual/{year}
```

### Parameters

- `symbol` (path parameter): Stock symbol (e.g., IBM, AAPL, MSFT)
- `year` (path parameter): Year in YYYY format (e.g., 2005, 2023)

### Example Requests

Using curl:

```bash
# Get IBM data for 2005
curl http://localhost:8000/symbols/IBM/annual/2005

# Get Apple data for 2023
curl http://localhost:8000/symbols/AAPL/annual/2023

# Get Microsoft data for 2020
curl http://localhost:8000/symbols/MSFT/annual/2020
```

### Example Response

```json
{
  "high": "80.8700",
  "low": "76.0600",
  "volume": "139457800"
}
```

### Response Fields

- `high`: Highest price for the symbol within the specified year
- `low`: Lowest price for the symbol within the specified year
- `volume`: Sum of all monthly trading volumes for the year

## How It Works

1. **First Request**: When you request data for a symbol/year combination that's not in the database:
   - API fetches monthly data from Alpha Vantage
   - Stores all 12 months of data in SQLite database
   - Calculates and returns aggregated annual values

2. **Subsequent Requests**: When data already exists in the database:
   - API queries local database directly (no external API call)
   - Returns aggregated values immediately

## Project Structure

```
market-api/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application and endpoints
│   ├── database.py          # Database operations and SQL queries
│   ├── models.py            # Pydantic models for request/response
│   └── services.py          # External API integration
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variable template
└── README.md               # This file
```

## Technology Stack

### Core Framework
- **FastAPI**: Modern, fast web framework for building APIs
  - Chosen for its automatic OpenAPI documentation, type validation, and async support
  - Built-in request/response validation using Pydantic

### Database
- **SQLite**: Lightweight, serverless database
  - No separate database server required
  - Perfect for local caching with low operational overhead
  - Direct SQL queries (no ORM) as per requirements

### HTTP Client
- **httpx**: Modern async HTTP client
  - Used for making requests to Alpha Vantage API
  - Supports async/await for better performance
  - Better timeout and error handling than requests

### Environment Management
- **python-dotenv**: Environment variable management
  - Securely loads API keys from .env file
  - Keeps sensitive credentials out of code

### ASGI Server
- **uvicorn**: Lightning-fast ASGI server
  - Required to run FastAPI applications
  - Supports hot reload during development

## Database Schema

### `monthly_data` table

```sql
CREATE TABLE monthly_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    volume INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(symbol, year, month)
);

CREATE INDEX idx_symbol_year ON monthly_data(symbol, year);
```

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid parameters (e.g., invalid year format)
- **404 Not Found**: No data available for the requested symbol/year
- **503 Service Unavailable**: External API error or rate limit exceeded
- **500 Internal Server Error**: Unexpected server errors

## Testing Tips

### Using Alpha Vantage Free Tier

With the free tier, you have 25 requests per day. To avoid exhausting your quota during testing:

1. **Use static demo URLs** (don't count against quota):
   - IBM demo: `https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY&symbol=IBM&apikey=demo`

2. **Test with cached data**: After the first request for a symbol/year, subsequent requests use the local database

3. **Check your database**: View stored data to verify caching works:
   ```bash
   sqlite3 market_data.db "SELECT * FROM monthly_data LIMIT 10;"
   ```

## Development

### Code Organization

- `main.py`: FastAPI application, routes, and endpoint handlers
- `database.py`: All database operations using raw SQL queries
- `services.py`: External API integration and data parsing
- `models.py`: Pydantic models for type validation

### Adding Features

The code is organized to make extensions straightforward:

- Add new endpoints in `main.py`
- Add database operations in `database.py`
- Add external integrations in `services.py`
- Add data models in `models.py`

## Troubleshooting

### Database file locked
If you get a "database is locked" error, ensure no other processes are accessing the database file.

### API key not working
Verify your API key is correctly set in the `.env` file and the file is in the project root directory.

### Rate limit exceeded
Free tier allows 25 requests/day. Wait 24 hours or use cached data from previous requests.

### Module not found errors
Ensure you've activated the virtual environment and installed all dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## License

This project is developed as a take-home assignment for Liquid Labs.

## Author

Developed as part of the Fintech Python take-home assignment (2026/Q1 v1)
