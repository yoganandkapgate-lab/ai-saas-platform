"""
Knowledge Base (RAG) — extract text from PDF/Excel/TXT, store in DB, retrieve for prompts.

Flow:
  1. Owner uploads catalog/price list/FAQ doc
  2. We extract text and split into chunks
  3. Store chunks in bot_knowledge table
  4. On incoming message: fetch chunks, inject into agent prompt
"""

import io
import os
from typing import Optional
import asyncpg
from app.db import get_pool

CHUNK_SIZE = 600      # chars per chunk
CHUNK_OVERLAP = 100   # overlap between chunks
MAX_CHUNKS_IN_PROMPT = 6


# --- DB Operations ---

async def ensure_knowledge_table():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS bot_knowledge (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                bot_id UUID NOT NULL,
                source_file VARCHAR(255) NOT NULL,
                chunk_index INT NOT NULL,
                chunk_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_bot_knowledge_bot_id ON bot_knowledge(bot_id);
        """)


async def save_chunks(bot_id: str, source_file: str, chunks: list[str]):
    pool = await get_pool()
    async with pool.acquire() as conn:
        # Remove old chunks for this source file
        await conn.execute(
            "DELETE FROM bot_knowledge WHERE bot_id = $1 AND source_file = $2",
            bot_id, source_file
        )
        # Insert new chunks
        await conn.executemany(
            "INSERT INTO bot_knowledge (bot_id, source_file, chunk_index, chunk_text) VALUES ($1, $2, $3, $4)",
            [(bot_id, source_file, i, chunk) for i, chunk in enumerate(chunks)]
        )


async def get_chunks(bot_id: str, query: str = "", max_chunks: int = MAX_CHUNKS_IN_PROMPT) -> list[str]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        if query:
            # Simple keyword search (no embeddings needed for MVP)
            rows = await conn.fetch(
                """
                SELECT chunk_text FROM bot_knowledge
                WHERE bot_id = $1 AND chunk_text ILIKE $2
                ORDER BY chunk_index LIMIT $3
                """,
                bot_id, f"%{query[:50]}%", max_chunks
            )
            if not rows:
                # Fallback: return first N chunks
                rows = await conn.fetch(
                    "SELECT chunk_text FROM bot_knowledge WHERE bot_id = $1 ORDER BY chunk_index LIMIT $2",
                    bot_id, max_chunks
                )
        else:
            rows = await conn.fetch(
                "SELECT chunk_text FROM bot_knowledge WHERE bot_id = $1 ORDER BY chunk_index LIMIT $2",
                bot_id, max_chunks
            )
        return [r["chunk_text"] for r in rows]


async def list_sources(bot_id: str) -> list[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT source_file, COUNT(*) as chunks, MAX(created_at) as uploaded_at
            FROM bot_knowledge WHERE bot_id = $1
            GROUP BY source_file ORDER BY uploaded_at DESC
            """,
            bot_id
        )
        return [{"source_file": r["source_file"], "chunks": r["chunks"], "uploaded_at": str(r["uploaded_at"])} for r in rows]


async def delete_source(bot_id: str, source_file: str):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM bot_knowledge WHERE bot_id = $1 AND source_file = $2",
            bot_id, source_file
        )


# --- Text Extraction ---

def extract_text(file_bytes: bytes, filename: str) -> str:
    name = filename.lower()

    if name.endswith(".pdf"):
        return _extract_pdf(file_bytes)
    elif name.endswith((".xlsx", ".xls")):
        return _extract_excel(file_bytes)
    elif name.endswith(".txt"):
        return file_bytes.decode("utf-8", errors="ignore")
    elif name.endswith(".csv"):
        return _extract_csv(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {filename}")


def _extract_pdf(file_bytes: bytes) -> str:
    import pdfplumber
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
            # Also extract tables
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    row_text = " | ".join(str(cell or "") for cell in row if cell)
                    if row_text.strip():
                        text_parts.append(row_text)
    return "\n".join(text_parts)


def _extract_excel(file_bytes: bytes) -> str:
    import pandas as pd
    text_parts = []
    xl = pd.ExcelFile(io.BytesIO(file_bytes))
    for sheet_name in xl.sheet_names:
        df = xl.parse(sheet_name)
        text_parts.append(f"[Sheet: {sheet_name}]")
        text_parts.append(df.to_string(index=False))
    return "\n".join(text_parts)


def _extract_csv(file_bytes: bytes) -> str:
    import pandas as pd
    df = pd.read_csv(io.BytesIO(file_bytes))
    return df.to_string(index=False)


# --- Chunking ---

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    if not text.strip():
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


# --- Main Entry Point ---

async def process_and_store(bot_id: str, file_bytes: bytes, filename: str) -> dict:
    await ensure_knowledge_table()
    text = extract_text(file_bytes, filename)
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("No readable text found in the file")
    await save_chunks(bot_id, filename, chunks)
    return {"filename": filename, "chunks": len(chunks), "chars": len(text)}


def build_knowledge_context(chunks: list[str]) -> str:
    """Format chunks for injection into agent system prompt."""
    if not chunks:
        return ""
    joined = "\n---\n".join(chunks)
    return f"\n\nBusiness Knowledge Base (use this to answer product/service questions):\n{joined}"
