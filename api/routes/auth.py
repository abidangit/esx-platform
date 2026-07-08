from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

@router.post("/register")
async def register(user_data: UserRegister, db: Session = Depends(None)):
    """Register new user"""
    try:
        password_hash = bcrypt.hashpw(user_data.password.encode(), bcrypt.gensalt())
        
        return {
            "status": "success",
            "message": "User registered successfully",
            "user": {
                "email": user_data.email,
                "full_name": user_data.full_name
            }
        }
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=400, detail="Registration failed")

@router.post("/login")
async def login(credentials: UserLogin, db: Session = Depends(None)):
    """User login"""
    try:
        return {
            "access_token": "mock_token_12345",
            "token_type": "bearer",
            "user": {
                "email": credentials.email,
                "id": "mock_user_id"
            }
        }
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=401, detail="Invalid credentials")

@router.post("/logout")
async def logout():
    """User logout"""
    return {"status": "success", "message": "Logged out successfully"}

@router.get("/me")
async def get_current_user():
    """Get current user info"""
    return {
        "id": "mock_user_id",
        "email": "user@example.com",
        "full_name": "Test User",
        "account_type": "retail",
        "kyc_status": "verified"
    }
