import httpx
import os
from datetime import datetime
from typing import Dict, List
from app.database import insert_monthly_data


ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"


class AlphaVantageError(Exception):
    """Custom exception for Alpha Vantage API errors."""
    pass


async def fetch_monthly_data(symbol: str) -> Dict:
    """
    Fetch monthly stock data from Alpha Vantage API.
    
    Args:
        symbol: Stock symbol (e.g., 'IBM', 'AAPL')
    
    Returns:
        Dictionary containing monthly time series data
    
    Raises:
        AlphaVantageError: If API request fails or returns invalid data
    """
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    if not api_key:
        raise AlphaVantageError("ALPHA_VANTAGE_API_KEY environment variable not set")
    
    params = {
        "function": "TIME_SERIES_MONTHLY",
        "symbol": symbol,
        "apikey": api_key
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(ALPHA_VANTAGE_BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Check for API error messages
            if "Error Message" in data:
                raise AlphaVantageError(f"Invalid symbol or API error: {data['Error Message']}")
            
            if "Note" in data:
                raise AlphaVantageError(f"API rate limit reached: {data['Note']}")
            
            if "Monthly Time Series" not in data:
                raise AlphaVantageError("Invalid API response: 'Monthly Time Series' not found")
            
            return data["Monthly Time Series"]
    
    except httpx.HTTPError as e:
        raise AlphaVantageError(f"HTTP error fetching data: {str(e)}")
    except Exception as e:
        raise AlphaVantageError(f"Error fetching data: {str(e)}")


def parse_and_store_monthly_data(symbol: str, year: int, monthly_data: Dict) -> None:
    """
    Parse monthly data from API response and store in database.
    
    Args:
        symbol: Stock symbol
        year: Year to filter and store data for
        monthly_data: Monthly time series data from Alpha Vantage
    """
    months_stored = 0
    
    for date_str, values in monthly_data.items():
        # Parse date (format: YYYY-MM-DD)
        date = datetime.strptime(date_str, "%Y-%m-%d")
        
        # Only store data for the requested year
        if date.year != year:
            continue
        
        # Extract required values
        high = float(values["2. high"])
        low = float(values["3. low"])
        volume = int(values["5. volume"])
        
        # Store in database
        insert_monthly_data(
            symbol=symbol,
            year=date.year,
            month=date.month,
            high=high,
            low=low,
            volume=volume
        )
        
        months_stored += 1
    
    if months_stored == 0:
        raise AlphaVantageError(f"No data available for {symbol} in year {year}")
