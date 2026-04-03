from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from app.routers import bots

app = FastAPI(
    title="Bot Factory API",
    description="AI Bot Factory - Intake, Claude Customization, n8n Deployer",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bots.router, prefix="/api/bots", tags=["bots"])

@app.get("/health")
async def health():
    return {"status": "healthy"}