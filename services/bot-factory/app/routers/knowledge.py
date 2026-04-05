from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.knowledge_base import process_and_store, list_sources, delete_source

router = APIRouter()

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB
ALLOWED = (".pdf", ".xlsx", ".xls", ".csv", ".txt")


@router.post("/upload")
async def upload_knowledge(
    file: UploadFile = File(...),
    bot_id: str = Form(...),
):
    if not file.filename or not file.filename.lower().endswith(ALLOWED):
        raise HTTPException(status_code=400, detail="Only PDF, Excel, CSV, TXT files allowed")

    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 20MB)")

    try:
        result = await process_and_store(bot_id, file_bytes, file.filename)
        return {"success": True, **result}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to process file")


@router.get("/{bot_id}")
async def get_sources(bot_id: str):
    sources = await list_sources(bot_id)
    return {"bot_id": bot_id, "sources": sources}


@router.delete("/{bot_id}/{source_file}")
async def remove_source(bot_id: str, source_file: str):
    await delete_source(bot_id, source_file)
    return {"success": True}
