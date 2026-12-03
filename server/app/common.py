import json
import uuid
from datetime import datetime


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def new_id() -> str:
    return uuid.uuid4().hex


def parse_json(text, default=None):
    if text is None or text == "":
        return default
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return default


def building_to_dict(row, include_config=False):
    data = {
        "id": row["id"],
        "name": row["name"],
        "sort": row["sort"],
        "published": bool(row["published"]),
        "updated_at": row["updated_at"],
    }
    if include_config:
        data["config"] = parse_json(row["config_json"], None)
        data["config_raw"] = row["config_json"] or ""
    return data


def template_to_dict(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "source": row["source"],
        "templateStorageUrl": f"/uploads/templates/{row['storage_path']}" if row["storage_path"] else "",
        "labeledDiagramUrl": f"/uploads/templates/{row['labeled_diagram_path']}" if row["labeled_diagram_path"] else "",
        "groupId": row["group_id"],
        "rooms": parse_json(row["rooms_json"], []),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
