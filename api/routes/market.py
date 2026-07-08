from fastapi import APIRouter
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/quotes")
async def get_market_quotes(symbols: str = None, limit: int = 50):
    """Get current market quotes"""
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "quotes": [
            {
                "symbol": "DASHEN",
                "name": "Dashen Bank SC",
                "last_price": 50000,
                "open_price": 48500,
                "high_price": 51000,
                "low_price": 48000,
                "close_price": 50000,
                "volume": 1500000,
                "change": 1500,
                "change_percent": 3.0
            },
            {
                "symbol": "AWASH",
                "name": "Awash International Bank",
                "last_price": 32000,
                "open_price": 31500,
                "high_price": 32500,
                "low_price": 31000,
                "close_price": 32000,
                "volume": 800000,
                "change": 500,
                "change_percent": 1.6
            },
            {
                "symbol": "MIDROC",
                "name": "Midroc Gold",
                "last_price": 25000,
                "open_price": 24500,
                "high_price": 25500,
                "low_price": 24000,
                "close_price": 25000,
                "volume": 600000,
                "change": 500,
                "change_percent": 2.0
            }
        ]
    }

@router.get("/securities")
async def get_securities():
    """Get all available securities"""
    return {
        "total": 5,
        "securities": [
            {"symbol": "DASHEN", "name": "Dashen Bank SC", "sector": "Banking"},
            {"symbol": "AWASH", "name": "Awash International Bank", "sector": "Banking"},
            {"symbol": "MIDROC", "name": "Midroc Gold", "sector": "Mining"},
            {"symbol": "ETHIO", "name": "Ethiopian Airlines", "sector": "Aviation"},
            {"symbol": "ADDIS", "name": "Addis Pharma", "sector": "Pharmaceuticals"}
        ]
    }

@router.get("/history/{symbol}")
async def get_price_history(symbol: str, period: str = "1D"):
    """Get historical price data"""
    return {
        "symbol": symbol,
        "period": period,
        "data": [
            {
                "timestamp": f"2026-07-0{i}",
                "open": 48000 + i * 100,
                "high": 49000 + i * 100,
                "low": 47000 + i * 100,
                "close": 48500 + i * 100,
                "volume": 1000000 + i * 10000
            } for i in range(1, 8)
        ]
    }

@router.get("/market-summary")
async def get_market_summary():
    """Get overall market summary"""
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "market_status": "open",
        "total_volume": 50000000,
        "total_value": 2500000000,
        "advancing": 35,
        "declining": 12,
        "unchanged": 3,
        "market_index": 5250.75,
        "index_change": 125.5,
        "index_change_percent": 2.44
    }
