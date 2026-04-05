import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

# Rate limiting
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.config import limiter

# Monitoring
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

_sentry_dsn = os.getenv("SENTRY_DSN", "")
if _sentry_dsn and not _sentry_dsn.startswith("https://your-"):
    sentry_sdk.init(
        dsn=_sentry_dsn,
        integrations=[FastApiIntegration()],
        traces_sample_rate=0.1,
    )

from app.routers import bots, data_analysis, workflows, knowledge
from app.routers.webhook import router as webhook_router
from app.routers.analytics import router as analytics_router
from app.routers.marketplace import router as marketplace_router
from app.routers.auth import router as auth_router
from app.routers.self_healing import router as self_healing_router
from app.routers.demo import router as demo_router

app = FastAPI(
    title="Bot Factory API",
    description="AI Bot Factory - God-Level Architecture with Kafka, LLM Routing, Self-Healing",
    version="0.2.0"
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

_cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(bots.router, prefix="/api/bots", tags=["bots"])
app.include_router(data_analysis.router, prefix="/api/analyze", tags=["data-analysis"])
app.include_router(workflows.router, prefix="/api/workflows", tags=["workflows"])
app.include_router(knowledge.router, prefix="/api/kb", tags=["knowledge"])
app.include_router(webhook_router, tags=["webhook"])
app.include_router(analytics_router, prefix="/api/analytics", tags=["analytics"])
app.include_router(marketplace_router, prefix="/api/marketplace", tags=["marketplace"])
app.include_router(self_healing_router, prefix="/api", tags=["self-healing"])
app.include_router(demo_router, prefix="/api", tags=["demo"])

@app.get("/health")
async def health():
    return {"status": "healthy", "version": "0.2.0", "features": ["kafka", "llm-routing", "self-healing"]}
