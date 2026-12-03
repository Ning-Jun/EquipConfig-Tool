"""SVG 模板管理：上传 / 解析结果(rooms)存储 / 分组 / 替换 / 底图 / 占用查询。"""
import json
import os

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from typing import List, Optional

from app.common import new_id, now_str, template_to_dict
from app.db import TEMPLATE_UPLOAD_DIR, get_db

router = APIRouter(prefix="/api/templates", tags=["templates"])

ALLOWED_SVG_EXT = {".svg"}
ALLOWED_DIAGRAM_EXT = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"}


async def _save_upload(file: UploadFile, filename: str) -> str:
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_SVG_EXT:
        raise HTTPException(status_code=400, detail=f"仅支持 .svg 文件，收到：{ext or '(无扩展名)'}")
    path = os.path.join(TEMPLATE_UPLOAD_DIR, filename)
    content = await file.read()
    with open(path, "wb") as fp:
        fp.write(content)
    return filename


def _fetch_template(conn, template_id):
    row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="模板不存在")
    return row


def get_template_usages_internal(conn, template_id):
    """扫描所有大楼配置，找出使用了该模板的楼层。"""
    usages = []
    buildings = conn.execute(
        "SELECT id, name, config_json FROM buildings WHERE config_json IS NOT NULL"
    ).fetchall()
    for b in buildings:
        try:
            config = json.loads(b["config_json"])
        except (TypeError, ValueError):
            continue
        floors = config.get("floors") if isinstance(config, dict) else None
        if not isinstance(floors, list):
            continue
        for floor in floors:
            if isinstance(floor, dict) and floor.get("templateId") == template_id:
                usages.append(
                    {
                        "buildingId": b["id"],
                        "buildingName": b["name"],
                        "floorLevel": floor.get("level"),
                        "floorName": floor.get("name"),
                    }
                )
    return usages


def _validate_rooms(rooms, context=""):
    if rooms is None:
        return None
    if not isinstance(rooms, list):
        raise HTTPException(status_code=400, detail=f"{context}rooms 数据格式无效")
    return json.dumps(rooms, ensure_ascii=False)


@router.get("")
def list_templates(name: Optional[str] = None):
    with get_db() as conn:
        if name:
            rows = conn.execute(
                "SELECT t.*, g.name AS group_name FROM templates t"
                " LEFT JOIN floor_groups g ON g.id = t.group_id"
                " WHERE t.name LIKE ? ORDER BY t.created_at DESC",
                (f"%{name}%",),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT t.*, g.name AS group_name FROM templates t"
                " LEFT JOIN floor_groups g ON g.id = t.group_id"
                " ORDER BY t.created_at DESC"
            ).fetchall()
        result = []
        for row in rows:
            item = template_to_dict(row)
            item["groupName"] = row["group_name"]
            result.append(item)
        return result


@router.post("/svg")
async def upload_template(file: UploadFile = File(...), rooms: Optional[str] = Form(None), groupId: Optional[str] = Form(None)):
    rooms_json = _validate_rooms(_parse_rooms_param(rooms))
    template_id = new_id()
    ts = now_str()
    storage_name = f"{template_id}.svg"
    await _save_upload(file, storage_name)
    with get_db() as conn:
        conn.execute(
            "INSERT INTO templates (id, name, source, storage_path, rooms_json, group_id, labeled_diagram_path, created_at, updated_at)"
            " VALUES (?, ?, 'upload', ?, ?, ?, NULL, ?, ?)",
            (template_id, os.path.splitext(file.filename or template_id)[0], storage_name, rooms_json, groupId or None, ts, ts),
        )
        row = _fetch_template(conn, template_id)
        return template_to_dict(row)


def _parse_rooms_param(rooms: Optional[str]):
    if rooms is None or rooms == "":
        return None
    try:
        return json.loads(rooms)
    except ValueError:
        raise HTTPException(status_code=400, detail="rooms 参数不是合法 JSON")


@router.post("/svg/batch")
async def upload_templates_batch(
    files: List[UploadFile] = File(...),
    roomsMap: Optional[str] = Form(None),
    groupId: Optional[str] = Form(None),
):
    rooms_map = {}
    if roomsMap:
        try:
            rooms_map = json.loads(roomsMap)
        except ValueError:
            raise HTTPException(status_code=400, detail="roomsMap 参数不是合法 JSON")
        if not isinstance(rooms_map, dict):
            raise HTTPException(status_code=400, detail="roomsMap 参数格式无效")

    created = []
    ts = now_str()
    with get_db() as conn:
        for index, file in enumerate(files):
            rooms_json = _validate_rooms(rooms_map.get(str(index)) or rooms_map.get(file.filename or ""))
            template_id = new_id()
            storage_name = f"{template_id}.svg"
            await _save_upload(file, storage_name)
            conn.execute(
                "INSERT INTO templates (id, name, source, storage_path, rooms_json, group_id, labeled_diagram_path, created_at, updated_at)"
                " VALUES (?, ?, 'upload', ?, ?, ?, NULL, ?, ?)",
                (template_id, os.path.splitext(file.filename or template_id)[0], storage_name, rooms_json, groupId or None, ts, ts),
            )
            created.append(template_id)

        result = []
        for template_id in created:
            row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
            result.append(template_to_dict(row))
        return result


@router.put("/batch/group")
def batch_assign_group(payload: dict):
    ids = payload.get("ids") or []
    group_id = payload.get("groupId")
    if not isinstance(ids, list) or not ids:
        raise HTTPException(status_code=400, detail="ids 不能为空")
    with get_db() as conn:
        if group_id:
            exists = conn.execute("SELECT id FROM floor_groups WHERE id = ?", (group_id,)).fetchone()
            if exists is None:
                raise HTTPException(status_code=404, detail="目标分组不存在")
        placeholders = ",".join("?" for _ in ids)
        conn.execute(
            f"UPDATE templates SET group_id = ?, updated_at = ? WHERE id IN ({placeholders})",
            [group_id, now_str(), *ids],
        )
        return {"ok": True, "updated": len(ids)}


@router.get("/{template_id}/usages")
def get_template_usages(template_id: str):
    with get_db() as conn:
        _fetch_template(conn, template_id)
        return get_template_usages_internal(conn, template_id)


@router.put("/{template_id}")
def rename_template(template_id: str, payload: dict):
    with get_db() as conn:
        row = _fetch_template(conn, template_id)
        name = str(payload.get("name") or "").strip() or row["name"]
        group_id = payload.get("groupId", row["group_id"])
        if group_id:
            exists = conn.execute("SELECT id FROM floor_groups WHERE id = ?", (group_id,)).fetchone()
            if exists is None:
                raise HTTPException(status_code=404, detail="分组不存在")
        conn.execute(
            "UPDATE templates SET name = ?, group_id = ?, updated_at = ? WHERE id = ?",
            (name, group_id, now_str(), template_id),
        )
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
        return template_to_dict(row)


@router.delete("/{template_id}")
def delete_template(template_id: str):
    with get_db() as conn:
        row = _fetch_template(conn, template_id)
        usages = get_template_usages_internal(conn, template_id)
        if usages:
            raise HTTPException(
                status_code=409,
                detail={"message": "该模板正在使用，禁止删除", "details": usages},
            )
        for path in (row["storage_path"], row["labeled_diagram_path"]):
            if path:
                file_path = os.path.join(TEMPLATE_UPLOAD_DIR, path)
                if os.path.exists(file_path):
                    os.remove(file_path)
        conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
        return {"ok": True}


@router.post("/{template_id}/replace")
async def replace_template(template_id: str, file: UploadFile = File(...), rooms: Optional[str] = Form(None)):
    rooms_json = _validate_rooms(_parse_rooms_param(rooms))
    with get_db() as conn:
        row = _fetch_template(conn, template_id)
        old_storage = row["storage_path"]
        storage_name = f"{template_id}.svg"
        await _save_upload(file, storage_name)
        conn.execute(
            "UPDATE templates SET storage_path = ?, rooms_json = COALESCE(?, rooms_json), updated_at = ? WHERE id = ?",
            (storage_name, rooms_json, now_str(), template_id),
        )
        if old_storage and old_storage != storage_name:
            old_path = os.path.join(TEMPLATE_UPLOAD_DIR, old_storage)
            if os.path.exists(old_path):
                os.remove(old_path)
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
        return template_to_dict(row)


@router.post("/{template_id}/labeled-diagram")
async def upload_labeled_diagram(template_id: str, file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_DIAGRAM_EXT:
        raise HTTPException(status_code=400, detail=f"底图不支持该格式：{ext or '(无扩展名)'}")
    with get_db() as conn:
        row = _fetch_template(conn, template_id)
        diagram_name = f"{template_id}-diagram{ext}"
        path = os.path.join(TEMPLATE_UPLOAD_DIR, diagram_name)
        content = await file.read()
        with open(path, "wb") as fp:
            fp.write(content)
        if row["labeled_diagram_path"] and row["labeled_diagram_path"] != diagram_name:
            old_path = os.path.join(TEMPLATE_UPLOAD_DIR, row["labeled_diagram_path"])
            if os.path.exists(old_path):
                os.remove(old_path)
        conn.execute(
            "UPDATE templates SET labeled_diagram_path = ?, updated_at = ? WHERE id = ?",
            (diagram_name, now_str(), template_id),
        )
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
        return template_to_dict(row)
