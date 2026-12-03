"""楼层分组 CRUD。"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.common import new_id, now_str
from app.db import get_db

router = APIRouter(prefix="/api/floor-groups", tags=["floor-groups"])


class GroupPayload(BaseModel):
    name: str


@router.get("")
def list_floor_groups():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM floor_groups ORDER BY created_at ASC").fetchall()
        return [dict(r) for r in rows]


@router.post("")
def create_floor_group(payload: GroupPayload):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="分组名称不能为空")
    group_id = new_id()
    ts = now_str()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO floor_groups (id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (group_id, name, ts, ts),
        )
        return dict(conn.execute("SELECT * FROM floor_groups WHERE id = ?", (group_id,)).fetchone())


@router.put("/{group_id}")
def update_floor_group(group_id: str, payload: GroupPayload):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="分组名称不能为空")
    with get_db() as conn:
        row = conn.execute("SELECT * FROM floor_groups WHERE id = ?", (group_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="分组不存在")
        conn.execute(
            "UPDATE floor_groups SET name = ?, updated_at = ? WHERE id = ?",
            (name, now_str(), group_id),
        )
        return dict(conn.execute("SELECT * FROM floor_groups WHERE id = ?", (group_id,)).fetchone())


@router.delete("/{group_id}")
def delete_floor_group(group_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM floor_groups WHERE id = ?", (group_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="分组不存在")
        conn.execute("UPDATE templates SET group_id = NULL WHERE group_id = ?", (group_id,))
        conn.execute("DELETE FROM floor_groups WHERE id = ?", (group_id,))
        return {"ok": True}
