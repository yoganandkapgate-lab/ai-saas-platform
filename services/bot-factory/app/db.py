from typing import Optional

_bots_db = {}

def saveBot(bot: dict):
    _bots_db[bot["id"]] = bot

def getBotById(bot_id: str) -> Optional[dict]:
    return _bots_db.get(bot_id)

def updateBotStatus(bot_id: str, status: str, progress: str = ""):
    if bot_id in _bots_db:
        _bots_db[bot_id]["status"] = status
        if progress:
            _bots_db[bot_id]["progress"] = progress