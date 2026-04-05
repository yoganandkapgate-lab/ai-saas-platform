from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from app.services.intake import process_intake
from app.services.customizer import generate_bot, get_bot_reply
from app.db import getBotById, getBotByPhone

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


class ReplyRequest(BaseModel):
    phone_number: str
    message: str
    phone_number_id: str


@router.post("/intake")
async def create_intake(form: IntakeForm, background_tasks: BackgroundTasks):
    bot = await process_intake(form)
    background_tasks.add_task(generate_bot, bot["id"])
    return {"bot_id": bot["id"], "status": bot["status"]}


@router.post("/generate")
async def generate_bot_endpoint(req: GenerateRequest):
    bot = await generate_bot(req.bot_id)
    return {"bot_id": bot["id"], "status": bot["status"]}


@router.get("/{bot_id}/status")
async def get_bot_status(bot_id: str):
    bot = await getBotById(bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")
    return {"bot_id": bot["id"], "status": bot["status"], "progress": bot.get("progress", "")}


@router.post("/respond")
async def respond_to_message(req: ReplyRequest):
    # Look up bot by whatsapp number to get its config (greeting, faqs, etc.)
    bot = await getBotByPhone(req.phone_number_id)
    reply = await get_bot_reply(req.message, bot)
    return {"reply": reply}