"""
Auth Router - JWT based authentication.
"""

import os
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import bcrypt as _bcrypt

class bcrypt:
    @staticmethod
    def hash(password: str) -> str:
        return _bcrypt.hashpw(password.encode(), _bcrypt.gensalt()).decode()

    @staticmethod
    def verify(password: str, hashed: str) -> bool:
        return _bcrypt.checkpw(password.encode(), hashed.encode())
import jwt
from app.db_auth import (
    create_user, get_user_by_email, get_user_by_id,
    create_organization, save_refresh_token, get_refresh_token,
    delete_refresh_token, init_auth_tables
)

router = APIRouter()

SECRET_KEY = os.getenv("JWT_SECRET", "super-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE = 30  # minutes
REFRESH_TOKEN_EXPIRE = 7  # days


class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    organization_name: str = None


class LoginRequest(BaseModel):
    email: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


def create_access_token(user_id, email: str, organization_id=None) -> str:
    payload = {
        "sub": str(user_id),
        "email": email,
        "org_id": str(organization_id) if organization_id else None,
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE),
        "type": "access"
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: str) -> tuple[str, datetime]:
    token = secrets.token_urlsafe(32)
    expires = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE)
    return token, expires


async def get_current_user(authorization: str = None) -> dict:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user = await get_user_by_id(payload.get("sub"))
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.on_event("startup")
async def startup():
    try:
        await init_auth_tables()
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Auth table init failed (DB may not be ready): {e}")


@router.post("/register")
async def register(req: RegisterRequest):
    existing = await get_user_by_email(req.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create organization if provided
    org_id = None
    if req.organization_name:
        org = await create_organization(req.organization_name)
        org_id = org["id"]
    
    # Create user
    password_hash = bcrypt.hash(req.password)
    user = await create_user(req.email, password_hash, req.name, org_id)
    
    # Generate tokens
    access_token = create_access_token(user["id"], user["email"], org_id)
    refresh_token, expires = create_refresh_token(user["id"])
    await save_refresh_token(user["id"], refresh_token, expires)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    }


@router.post("/login")
async def login(req: LoginRequest):
    user = await get_user_by_email(req.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not bcrypt.verify(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(user["id"], user["email"], user.get("organization_id"))
    refresh_token, expires = create_refresh_token(user["id"])
    await save_refresh_token(user["id"], refresh_token, expires)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    }


@router.post("/refresh")
async def refresh_token(req: RefreshRequest):
    token_data = await get_refresh_token(req.refresh_token)
    if not token_data:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    
    user = await get_user_by_id(token_data["user_id"])
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Generate new tokens
    access_token = create_access_token(user["id"], user["email"], user.get("organization_id"))
    new_refresh_token, expires = create_refresh_token(user["id"])
    
    # Delete old refresh token
    await delete_refresh_token(req.refresh_token)
    await save_refresh_token(user["id"], new_refresh_token, expires)
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token
    }


@router.post("/logout")
async def logout(refresh_token: str = None):
    if refresh_token:
        await delete_refresh_token(refresh_token)
    return {"message": "Logged out successfully"}


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "name": current_user["name"],
        "role": current_user["role"],
        "organization_id": current_user.get("organization_id"),
        "org_name": current_user.get("org_name")
    }