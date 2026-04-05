"""
Celery tasks for async operations.
"""

from app.config import celery_app
import httpx
import os


@celery_app.task(name="send_whatsapp_message")
def send_whatsapp_message_task(to: str, message: str, phone_id: str = None, token: str = None):
    """Send WhatsApp message asynchronously."""
    token = token or os.getenv("META_WHATSAPP_TOKEN", os.getenv("WHATSAPP_TOKEN"))
    phone_id = phone_id or os.getenv("META_PHONE_NUMBER_ID", os.getenv("WHATSAPP_PHONE_ID"))
    
    if not token or not phone_id:
        return {"error": "Missing WhatsApp credentials"}
    
    url = f"https://graph.facebook.com/v18.0/{phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {"body": message},
    }
    
    try:
        response = httpx.post(url, headers=headers, json=data, timeout=30.0)
        return {"success": True, "response": response.json()}
    except Exception as e:
        return {"error": str(e)}


@celery_app.task(name="bulk_send_messages")
def bulk_send_messages_task(messages: list):
    """Send multiple WhatsApp messages."""
    results = []
    for msg in messages:
        result = send_whatsapp_message_task.delay(msg["to"], msg["message"])
        results.append({"to": msg["to"], "task_id": result.id})
    return {"sent": len(results)}


@celery_app.task(name="extract_pdf_text")
def extract_pdf_text_task(file_bytes: bytes, filename: str):
    """Extract text from PDF asynchronously."""
    import io
    import pdfplumber
    
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return {"text": "\n".join(text_parts), "pages": len(text_parts)}


@celery_app.task(name="generate_embeddings")
def generate_embeddings_task(text_chunks: list, bot_id: str):
    """Generate embeddings for RAG (placeholder for actual embedding model)."""
    # In production, use OpenAI embeddings or similar
    # For now, return simple hash-based vectors
    import hashlib
    
    embeddings = []
    for chunk in text_chunks:
        # Simple hash as placeholder
        vec = [int(hashlib.sha256(chunk.encode()).hexdigest()[i:i+2], 16) / 255 
               for i in range(0, 32, 2)]
        embeddings.append(vec)
    
    return {"bot_id": bot_id, "embeddings": embeddings, "count": len(embeddings)}