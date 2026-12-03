"""配置 JSON 导入与读取（用于跨环境迁移配置）。"""
import json
import os

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.common import new_id, now_str, parse_json
from app.db import get_db

router = APIRouter(prefix="/api/configs", tags=["configs"])


@router.post("/json")
async def upload_config_json(file: UploadFile = File(...)):
    content = await file.read()
    try:
        config = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise HTTPException(status_code=400, detail="JSON 文件格式无效")
    if not isinstance(config, dict):
        raise HTTPException(status_code=400, detail="配置必须是一个 JSON 对象")
    config_id = new_id()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO configs (id, config_json, created_at) VALUES (?, ?, ?)",
            (config_id, json.dumps(config, ensure_ascii=False), now_str()),
        )
        return {"id": config_id}


@router.get("/{config_id}")
def get_config(config_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM configs WHERE id = ?", (config_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="配置不存在")
        return {"id": row["id"], "config": parse_json(row["config_json"], {})}
