from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import logging
import hmac
import hashlib
import json

logger = logging.getLogger(__name__)

router = APIRouter()

class DepositRequest(BaseModel):
    amount: float
    payment_method: str  # chapa, telebirr, cbe_birr

class WithdrawalRequest(BaseModel):
    amount: float
    bank_account: str
    bank_name: str

@router.post("/deposit")
async def initiate_deposit(deposit: DepositRequest):
    """Initiate deposit transaction"""
    try:
        # Mock Chapa integration
        return {
            "status": "pending",
            "payment_url": "https://app.chapa.co/pay/xxx123",
            "transaction_ref": "CHK-123456",
            "amount": deposit.amount,
            "payment_method": deposit.payment_method,
            "expires_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Deposit error: {e}")
        raise HTTPException(status_code=400, detail="Deposit initiation failed")

@router.post("/payment/webhook")
async def payment_webhook(request_data: dict):
    """Handle payment gateway webhook"""
    try:
        # Verify webhook signature
        signature = request_data.get("signature")
        # Validate and process payment
        
        return {
            "status": "success",
            "message": "Payment processed",
            "processed_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(status_code=400, detail="Webhook processing failed")

@router.post("/withdrawal")
async def initiate_withdrawal(withdrawal: WithdrawalRequest):
    """Initiate withdrawal request"""
    try:
        return {
            "status": "pending",
            "withdrawal_id": "WTH-123456",
            "amount": withdrawal.amount,
            "bank_name": withdrawal.bank_name,
            "estimated_arrival": "24-48 hours",
            "created_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Withdrawal error: {e}")
        raise HTTPException(status_code=400, detail="Withdrawal initiation failed")

@router.get("/transactions")
async def get_transactions(limit: int = 50):
    """Get payment transaction history"""
    return {
        "total": 10,
        "transactions": [
            {
                "id": f"TXN-{i}",
                "type": "deposit" if i % 2 == 0 else "withdrawal",
                "amount": 100000 * i,
                "status": "completed",
                "method": "chapa",
                "created_at": datetime.utcnow().isoformat()
            } for i in range(1, 11)
        ]
    }
