from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.intake import process_intake
from app.services.customizer import generate_bot
from app.db import getBotById

router = APIRouter()

class IntakeForm(BaseModel):
    business_name: str
    industry: str
    whatsapp_number: str
    email: str
    description: str
    products: list[dict]
    tone: str

class GenerateRequest(BaseModel):
    bot_id: str

@router.post("/intake")
async def create_intake(form: IntakeForm):
    bot = await process_intake(form)
    return {"bot_id": bot["id"], "status": bot["status"]}

@router.post("/generate")
async def generate_bot_endpoint(req: GenerateRequest):
    bot = await generate_bot(req.bot_id)
    return {"bot_id": bot["id"], "status": bot["status"]}

@router.get("/{bot_id}/status")
async def get_bot_status(bot_id: str):
    bot = getBotById(bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    return {"bot_id": bot["id"], "status": bot["status"], "progress": bot.get("progress", "")}