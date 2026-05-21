import sqlite3
import os
from contextlib import contextmanager
from typing import Generator

DATABASE_PATH = os.getenv("DATABASE_PATH", "market_data.db")


def get_connection() -> sqlite3.Connection:
    """Create and return a database connection."""
    conn = sqlite3.Connection(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Context manager for database connections."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database() -> None:
    """Initialize the database schema."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Create monthly_data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS monthly_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                year INTEGER NOT NULL,
                month INTEGER NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                volume INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, year, month)
            )
        """)
        
        # Create index for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_symbol_year 
            ON monthly_data(symbol, year)
        """)
        
        conn.commit()


def check_data_exists(symbol: str, year: int) -> bool:
    """Check if data for a given symbol and year exists in the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT COUNT(*) as count 
            FROM monthly_data 
            WHERE symbol = ? AND year = ?
            """,
            (symbol, year)
        )
        result = cursor.fetchone()
        # Should have 12 months of data
        return result["count"] == 12


def insert_monthly_data(symbol: str, year: int, month: int, high: float, low: float, volume: int) -> None:
    """Insert monthly data into the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO monthly_data (symbol, year, month, high, low, volume)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (symbol, year, month, high, low, volume)
        )


def get_annual_aggregates(symbol: str, year: int) -> dict:
    """Calculate annual aggregates from monthly data."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT 
                MAX(high) as high,
                MIN(low) as low,
                SUM(volume) as volume
            FROM monthly_data
            WHERE symbol = ? AND year = ?
            """,
            (symbol, year)
        )
        result = cursor.fetchone()
        
        if result is None or result["high"] is None:
            return None
        
        return {
            "high": str(result["high"]),
            "low": str(result["low"]),
            "volume": str(result["volume"])
        }
