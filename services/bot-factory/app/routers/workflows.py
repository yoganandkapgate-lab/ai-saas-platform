from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.workflow_builder import deploy_workflow, get_all_templates
from app.db import getBotById

router = APIRouter()


class DeployRequest(BaseModel):
    bot_id: str
    template_id: str
    params: dict = {}


@router.get("/templates")
async def list_templates():
    """List all available automation templates."""
    return {"templates": get_all_templates()}


@router.post("/deploy")
async def deploy(req: DeployRequest):
    """Deploy a workflow template for a bot."""
    bot = await getBotById(req.bot_id)
    if not bot:
        raise HTTPException(status_code=404, detail="Bot not found")

    try:
        result = await deploy_workflow(req.template_id, bot, req.params)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=f"n8n error: {e}")
    except Exception:
        raise HTTPException(status_code=500, detail="Workflow deployment failed")


@router.get("/templates/{template_id}")
async def get_template(template_id: str):
    templates = {t["id"]: t for t in get_all_templates()}
    if template_id not in templates:
        raise HTTPException(status_code=404, detail="Template not found")
    return templates[template_id]
