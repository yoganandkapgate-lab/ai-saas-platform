"""
Vector store using pgvector for RAG embeddings.
"""

import asyncpg
import os
import numpy as np

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ai_saas")

_pool = None


async def get_pool():
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL)
    return _pool


async def init_vector_extension():
    """Enable pgvector extension."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")


async def create_embeddings_table():
    """Create table for embeddings."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS bot_embeddings (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                bot_id UUID NOT NULL,
                chunk_text TEXT NOT NULL,
                embedding vector(1536),
                source_file TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_bot_embeddings_bot_id ON bot_embeddings(bot_id);
        """)


async def store_embedding(bot_id: str, chunk_text: str, embedding: list, source_file: str = None):
    """Store a single embedding."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO bot_embeddings (bot_id, chunk_text, embedding, source_file)
               VALUES ($1, $2, $3, $4)""",
            bot_id, chunk_text, embedding, source_file
        )


async def search_similar(bot_id: str, query_embedding: list, top_k: int = 5) -> list:
    """Search for similar chunks using cosine similarity."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        # pgvector uses <=> operator for cosine distance
        rows = await conn.fetch(
            """
            SELECT chunk_text, 1 - (embedding <=> $2) as similarity
            FROM bot_embeddings
            WHERE bot_id = $1
            ORDER BY embedding <=> $2
            LIMIT $3
            """,
            bot_id, query_embedding, top_k
        )
        return [{"text": r["chunk_text"], "similarity": r["similarity"]} for r in rows]


def cosine_similarity(a: list, b: list) -> float:
    """Calculate cosine similarity between two vectors."""
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


async def init_vector_store():
    """Initialize vector store - call on startup."""
    try:
        await init_vector_extension()
        await create_embeddings_table()
        print("Vector store initialized")
    except Exception as e:
        print(f"Vector store init failed (pgvector not available): {e}")
        # Fall back to simple text search without embeddings