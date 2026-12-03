"""FloorPlan Studio 后端服务（FastAPI + SQLite）。"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db import UPLOAD_DIR, init_db
from app.routers import buildings, configs, floor_groups, templates

app = FastAPI(title="FloorPlan Studio API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(buildings.router)
app.include_router(templates.router)
app.include_router(floor_groups.router)
app.include_router(configs.router)

# 模板 / 底图等上传文件的静态访问
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok"}
