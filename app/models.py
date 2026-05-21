from pydantic import BaseModel


class AnnualStockData(BaseModel):
    """Response model for annual stock data."""
    high: str
    low: str
    volume: str


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str
    detail: str = None
