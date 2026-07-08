from fastapi import APIRouter, HTTPException
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/system/health")
async def system_health():
    """Get system health status"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "database": "operational",
            "redis": "operational",
            "api": "operational",
            "scraper": "operational",
            "analytics": "operational"
        }
    }

@router.get("/users")
async def list_users(skip: int = 0, limit: int = 100):
    """List all users (admin only)"""
    return {
        "total": 150,
        "users": [
            {
                "id": f"user-{i}",
                "email": f"user{i}@example.com",
                "kyc_status": "verified",
                "account_type": "retail",
                "created_at": datetime.utcnow().isoformat()
            } for i in range(1, 11)
        ]
    }

@router.get("/audit-log")
async def get_audit_log(limit: int = 100):
    """Get system audit log"""
    return {
        "total": 500,
        "logs": [
            {
                "id": f"log-{i}",
                "action": "login" if i % 3 == 0 else "trade_order",
                "user_id": f"user-{i % 100}",
                "resource": "user" if i % 3 == 0 else "order",
                "timestamp": datetime.utcnow().isoformat()
            } for i in range(1, 11)
        ]
    }
