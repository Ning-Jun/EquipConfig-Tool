"""大楼 CRUD 与配置保存。"""
import json

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.common import building_to_dict, new_id, now_str
from app.db import get_db

router = APIRouter(prefix="/api/buildings", tags=["buildings"])


class BuildingCreate(BaseModel):
    name: str
    sort: Optional[int] = 0
    published: Optional[bool] = False


class BuildingUpdate(BaseModel):
    name: Optional[str] = None
    sort: Optional[int] = None
    published: Optional[bool] = None


class ConfigPayload(BaseModel):
    config: dict


def _fetch_building(conn, building_id):
    row = conn.execute(
        "SELECT * FROM buildings WHERE id = ?", (building_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="大楼不存在")
    return row


@router.get("")
def list_buildings():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM buildings ORDER BY sort ASC, name ASC, updated_at DESC"
        ).fetchall()
        return [building_to_dict(r) for r in rows]


@router.post("")
def create_building(payload: BuildingCreate):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="大楼名称不能为空")
    building_id = new_id()
    ts = now_str()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO buildings (id, name, sort, published, config_json, created_at, updated_at)"
            " VALUES (?, ?, ?, ?, NULL, ?, ?)",
            (building_id, name, payload.sort or 0, 1 if payload.published else 0, ts, ts),
        )
        row = _fetch_building(conn, building_id)
        return building_to_dict(row)


@router.get("/{building_id}")
def get_building(building_id: str):
    with get_db() as conn:
        row = _fetch_building(conn, building_id)
        return building_to_dict(row, include_config=True)


@router.put("/{building_id}")
def update_building(building_id: str, payload: BuildingUpdate):
    with get_db() as conn:
        row = _fetch_building(conn, building_id)
        name = payload.name.strip() if payload.name else row["name"]
        if not name:
            raise HTTPException(status_code=400, detail="大楼名称不能为空")
        sort = payload.sort if payload.sort is not None else row["sort"]
        published = 1 if (payload.published if payload.published is not None else bool(row["published"])) else 0
        conn.execute(
            "UPDATE buildings SET name = ?, sort = ?, published = ?, updated_at = ? WHERE id = ?",
            (name, sort, published, now_str(), building_id),
        )
        row = _fetch_building(conn, building_id)
        return building_to_dict(row)


@router.delete("/{building_id}")
def delete_building(building_id: str):
    with get_db() as conn:
        _fetch_building(conn, building_id)
        conn.execute("DELETE FROM buildings WHERE id = ?", (building_id,))
        return {"ok": True}


@router.put("/{building_id}/config")
def update_building_config(building_id: str, payload: ConfigPayload):
    with get_db() as conn:
        _fetch_building(conn, building_id)
        conn.execute(
            "UPDATE buildings SET config_json = ?, updated_at = ? WHERE id = ?",
            (json.dumps(payload.config, ensure_ascii=False), now_str(), building_id),
        )
        row = _fetch_building(conn, building_id)
        return building_to_dict(row, include_config=True)
