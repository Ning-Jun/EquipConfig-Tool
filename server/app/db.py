"""SQLite 连接与建表。"""
import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
TEMPLATE_UPLOAD_DIR = os.path.join(UPLOAD_DIR, "templates")
DB_PATH = os.path.join(DATA_DIR, "floorplan.db")

for d in (DATA_DIR, UPLOAD_DIR, TEMPLATE_UPLOAD_DIR):
    os.makedirs(d, exist_ok=True)

SCHEMA = """
CREATE TABLE IF NOT EXISTS buildings (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    sort        INTEGER DEFAULT 0,
    published   INTEGER DEFAULT 0,
    config_json TEXT,
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS floor_groups (
    id         TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS templates (
    id                   TEXT PRIMARY KEY,
    name                 TEXT NOT NULL,
    source               TEXT DEFAULT 'upload',
    storage_path         TEXT,
    rooms_json           TEXT,
    group_id             TEXT,
    labeled_diagram_path TEXT,
    created_at           TEXT NOT NULL,
    updated_at           TEXT NOT NULL,
    FOREIGN KEY (group_id) REFERENCES floor_groups (id)
);

CREATE TABLE IF NOT EXISTS configs (
    id          TEXT PRIMARY KEY,
    config_json TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
"""


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript(SCHEMA)
