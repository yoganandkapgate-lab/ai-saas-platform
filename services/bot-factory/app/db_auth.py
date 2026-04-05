"""
Database models for users, organizations, and JWT auth.
"""

import asyncpg
import os
import json
from typing import Optional

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ai_saas")

_pool: Optional[asyncpg.Pool] = None


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        import asyncio
        _pool = await asyncio.wait_for(asyncpg.create_pool(DATABASE_URL), timeout=5.0)
    return _pool


async def init_auth_tables():
    """Create users and organizations tables."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        # Organizations table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS organizations (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name TEXT NOT NULL,
                plan TEXT DEFAULT 'free',
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Users table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT,
                organization_id UUID REFERENCES organizations(id),
                role TEXT DEFAULT 'member',
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Refresh tokens table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS refresh_tokens (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id UUID REFERENCES users(id) ON DELETE CASCADE,
                token TEXT UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Update bots table to link to organization
        await conn.execute("""
            ALTER TABLE bots ADD COLUMN IF NOT EXISTS organization_id UUID REFERENCES organizations(id)
        """)

        print("Auth tables initialized")


async def create_user(email: str, password_hash: str, name: str, organization_id: str = None) -> dict:
    pool = await get_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow(
            """
            INSERT INTO users (email, password_hash, name, organization_id)
            VALUES ($1, $2, $3, $4)
            RETURNING id, email, name, organization_id, role, created_at
            """,
            email, password_hash, name, organization_id
        )
        return dict(user)


async def get_user_by_email(email: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow(
            "SELECT * FROM users WHERE email = $1",
            email
        )
        return dict(user) if user else None


async def get_user_by_id(user_id: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow(
            """
            SELECT u.id, u.email, u.name, u.role, u.organization_id, o.name as org_name
            FROM users u
            LEFT JOIN organizations o ON u.organization_id = o.id
            WHERE u.id = $1
            """,
            user_id
        )
        return dict(user) if user else None


async def create_organization(name: str) -> dict:
    pool = await get_pool()
    async with pool.acquire() as conn:
        org = await conn.fetchrow(
            "INSERT INTO organizations (name) VALUES ($1) RETURNING *",
            name
        )
        return dict(org)


async def save_refresh_token(user_id: str, token: str, expires_at):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO refresh_tokens (user_id, token, expires_at) VALUES ($1, $2, $3)",
            user_id, token, expires_at
        )


async def get_refresh_token(token: str) -> Optional[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM refresh_tokens WHERE token = $1 AND expires_at > NOW()",
            token
        )
        return dict(row) if row else None


async def delete_refresh_token(token: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM refresh_tokens WHERE token = $1", token)


# Keep existing bot functions
from .db import saveBot, getBotById, getBotByPhone, updateBotStatus, saveBotConfig, get_pool as _get_pool


def get_pool():
    return _get_pool()