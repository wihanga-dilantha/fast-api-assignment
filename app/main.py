from fastapi import FastAPI, HTTPException, Path, Response
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv

# Load environment variables as early as possible
load_dotenv()

from app.models import AnnualStockData, ErrorResponse
from app.database import (
    initialize_database,
    check_data_exists,
    get_annual_aggregates
)
from app.services import (
    fetch_monthly_data,
    parse_and_store_monthly_data,
    AlphaVantageError
)

# Initialize FastAPI app
app = FastAPI(
    title="Market Data API",
    description="REST API for fetching and caching stock market data",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    initialize_database()


@app.get("/")
async def root():
    """Root endpoint providing API information."""
    return {
        "message": "Market Data API",
        "version": "1.0.0",
        "endpoints": {
            "annual_data": "/symbols/{symbol}/annual/{year}"
        }
    }


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Handle favicon requests to prevent 404 errors in browser logs."""
    return Response(status_code=204)


@app.get(
    "/symbols/{symbol}/annual/{year}",
    response_model=AnnualStockData,
    responses={
        200: {"description": "Annual stock data retrieved successfully"},
        400: {"description": "Invalid request parameters"},
        404: {"description": "Data not found"},
        500: {"description": "Internal server error"},
        503: {"description": "External API error"}
    }
)
async def get_annual_stock_data(
    symbol: str = Path(..., description="Stock symbol (e.g., IBM, AAPL, MSFT)", min_length=1, max_length=10),
    year: int = Path(..., description="Year in YYYY format", ge=1900, le=2100)
):
    """
    Get annual stock data for a given symbol and year.
    
    Returns the highest price, lowest price, and total trading volume
    by aggregating 12 monthly data points.
    
    If data is not cached, it will be fetched from Alpha Vantage API
    and stored in the local database.
    """
    try:
        # Convert symbol to uppercase for consistency
        symbol = symbol.upper()
        
        # Check if data exists in database
        data_exists = check_data_exists(symbol, year)
        
        if not data_exists:
            # Fetch from external API
            try:
                monthly_data = await fetch_monthly_data(symbol)
                parse_and_store_monthly_data(symbol, year, monthly_data)
            except AlphaVantageError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Failed to fetch data from external API: {str(e)}"
                )
        
        # Get aggregated data from database
        result = get_annual_aggregates(symbol, year)
        
        if result is None:
            raise HTTPException(
                status_code=404,
                detail=f"No data available for {symbol} in year {year}"
            )
        
        return AnnualStockData(**result)
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid request parameters: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler for HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
