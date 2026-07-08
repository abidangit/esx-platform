from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class TradeOrder(BaseModel):
    symbol: str
    order_type: str  # buy or sell
    quantity: int
    unit_price: float
    validity_type: str = "day"

class OrderResponse(BaseModel):
    order_id: str
    symbol: str
    order_type: str
    quantity: int
    status: str
    created_at: datetime

@router.post("/orders")
async def create_order(order: TradeOrder):
    """Create new trading order"""
    try:
        return {
            "order_id": "ORD-123456",
            "symbol": order.symbol,
            "order_type": order.order_type,
            "quantity": order.quantity,
            "unit_price": order.unit_price,
            "total_value": order.quantity * order.unit_price,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Order creation error: {e}")
        raise HTTPException(status_code=400, detail="Order creation failed")

@router.get("/orders")
async def get_orders(status: Optional[str] = None, limit: int = 50):
    """Get user's orders"""
    return {
        "total": 5,
        "orders": [
            {
                "order_id": f"ORD-{i}",
                "symbol": "DASHEN",
                "quantity": 100 * i,
                "status": "filled" if i % 2 == 0 else "pending",
                "created_at": datetime.utcnow().isoformat()
            } for i in range(1, 6)
        ]
    }

@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    """Get specific order details"""
    return {
        "order_id": order_id,
        "symbol": "DASHEN",
        "quantity": 100,
        "unit_price": 50000,
        "status": "filled",
        "filled_quantity": 100,
        "average_filled_price": 50000,
        "commission": 50,
        "created_at": datetime.utcnow().isoformat()
    }

@router.delete("/orders/{order_id}")
async def cancel_order(order_id: str):
    """Cancel pending order"""
    return {
        "status": "success",
        "message": f"Order {order_id} cancelled",
        "cancelled_at": datetime.utcnow().isoformat()
    }
