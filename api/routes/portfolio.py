from fastapi import APIRouter
from datetime import datetime
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/summary")
async def get_portfolio_summary():
    """Get user's portfolio summary"""
    return {
        "total_value": 5000000,
        "cash_balance": 500000,
        "invested_amount": 4500000,
        "total_gain_loss": 250000,
        "gain_loss_percentage": 5.88,
        "holdings_count": 5,
        "updated_at": datetime.utcnow().isoformat()
    }

@router.get("/holdings")
async def get_holdings():
    """Get user's current holdings"""
    return {
        "total": 5,
        "holdings": [
            {
                "symbol": "DASHEN",
                "quantity": 1000,
                "average_buy_price": 45000,
                "current_price": 50000,
                "total_cost": 45000000,
                "current_value": 50000000,
                "unrealized_gain": 5000000,
                "gain_percentage": 11.11
            },
            {
                "symbol": "AWASH",
                "quantity": 500,
                "average_buy_price": 30000,
                "current_price": 32000,
                "total_cost": 15000000,
                "current_value": 16000000,
                "unrealized_gain": 1000000,
                "gain_percentage": 6.67
            }
        ]
    }

@router.get("/performance")
async def get_performance(period: str = "1M"):
    """Get portfolio performance metrics"""
    return {
        "period": period,
        "total_return": 5.88,
        "annualized_return": 70.56,
        "volatility": 15.5,
        "sharpe_ratio": 4.55,
        "max_drawdown": -8.5,
        "trades_count": 25,
        "winning_trades": 18,
        "win_rate": 72.0
    }

@router.get("/allocation")
async def get_asset_allocation():
    """Get asset allocation breakdown"""
    return {
        "allocation": [
            {"sector": "Banking", "percentage": 45.5},
            {"sector": "Insurance", "percentage": 20.0},
            {"sector": "Mining", "percentage": 15.5},
            {"sector": "Aviation", "percentage": 12.0},
            {"sector": "Cash", "percentage": 7.0}
        ]
    }
