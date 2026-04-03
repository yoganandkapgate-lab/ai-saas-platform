from pydantic import BaseModel
from typing import Optional
import uuid

class IntakeResult(BaseModel):
    id: str
    customer_id: str
    business_name: str
    industry: str
    whatsapp_number: str
    email: str
    description: str
    products: list[dict]
    tone: str
    status: str = "generating"
    created_at: str

async def process_intake(form) -> dict:
    customer_id = str(uuid.uuid4())
    bot_id = str(uuid.uuid4())
    
    result = {
        "id": bot_id,
        "customer_id": customer_id,
        "business_name": form.business_name,
        "industry": form.industry,
        "whatsapp_number": form.whatsapp_number,
        "email": form.email,
        "description": form.description,
        "products": form.products,
        "tone": form.tone,
        "status": "generating",
        "progress": "analyzing",
        "created_at": "now"
    }
    
    return result