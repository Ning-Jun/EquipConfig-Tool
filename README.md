# FloorPlan Studio — 楼层图纸工具

独立的楼层图纸绘制与 3D 展示工具：上传 SVG 户型/平面图模板，自动生成 Three.js 3D 楼体，可对每个空间（房间）配置名称、状态、分组等属性，并在平面上放置自定义标注点位，支持整楼/单层视角保存与恢复。

- 前端：Vue 3 + Vite + Element Plus + Tailwind CSS + Three.js
- 后端：Python FastAPI + SQLite（零外部依赖，开箱即用）

## 功能一览

| 模块 | 说明 |
| --- | --- |
| 大楼列表 | 大楼 CRUD、排序、复制、JSON 配置导入/导出、删除前备份下载 |
| 模板配置 | SVG 模板上传（前端解析出 rooms 轮廓）、重命名、分组、替换、底图上传、占用检查 |
| 楼层分组 | 模板分组的增删改查 |
| 基础配置 | 状态/分组定义、默认层数、层间距、楼板厚度、透明度、缩放（localStorage） |
| 3D 编辑器 | 楼层堆叠建模、空间拾取与属性覆盖、自定义标注点位（添加/拖拽/锁定/复制）、每层与整楼相机视角、GLTF 导出 |
| 查看器 | 整楼查看、单层详情（只读标注、空间名称开关） |

## 目录结构

```
floorplan-studio/
├── frontend/               # Vue 3 前端
│   ├── src/
│   │   ├── api/            # 请求封装与接口定义
│   │   ├── components/drawing/
│   │   │   └── FloorConfigurator.vue   # 核心 3D 图纸组件（编辑/查看复用）
│   │   ├── views/          # 大楼列表 / 模板配置 / 分组 / 基础配置 / 编辑器 / 查看器
│   │   ├── stores/         # 基础配置（localStorage）
│   │   ├── styles/         # 设计规范与公共样式
│   │   └── router/
│   └── vite.config.js      # dev 代理 /api、/uploads → 后端
├── server/                 # FastAPI + SQLite 后端
│   ├── main.py
│   ├── app/
│   │   ├── db.py           # SQLite 连接与建表
│   │   ├── common.py
│   │   └── routers/        # buildings / templates / floor_groups / configs
│   ├── data/               # floorplan.db（自动创建，已 gitignore）
│   └── uploads/            # 模板与底图文件（自动创建，已 gitignore）
└── docs/REQUIREMENTS.md    # 独立需求说明
```

## 快速开始

### 1. 启动后端

```bash
cd server
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

数据库与上传目录会在首次启动时自动创建。接口文档：http://127.0.0.1:8000/docs

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev   # http://localhost:5180
```

开发模式下 Vite 已将 `/api` 与 `/uploads` 代理到 `http://127.0.0.1:8000`（可通过环境变量 `FLOORPLAN_API_TARGET` 覆盖）。

### 3. 生产构建

```bash
npm run build
```

## 使用流程

1. **楼层分组** → 新建分组（可选）
2. **模板配置** → 上传 SVG 模板（建议每个楼层一张 SVG，路径元素带 id 可作为空间标识），前端解析出 `rooms`（多边形轮廓 + 洞口）并上传
3. **大楼列表** → 新建大楼，进入编辑器
4. **编辑器** → 选择每层模板生成 3D 楼体 → 点击空间配置名称/状态/分组 → 切换加标注模式放置自定义点位 → 保存
5. **大楼列表** → "查看立体图" 进入查看器；单层详情通过 `/floor-detail?id=xxx&level=n` 访问

## 核心 API 一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET/POST | `/api/buildings` | 大楼列表 / 新建 |
| GET/PUT/DELETE | `/api/buildings/{id}` | 详情 / 更新（名称、排序、推送开关）/ 删除 |
| PUT | `/api/buildings/{id}/config` | 保存整楼编辑配置 JSON |
| GET | `/api/templates` | 模板列表（含 rooms） |
| POST | `/api/templates/svg` `/api/templates/svg/batch` | 上传模板（含解析结果 roomsMap） |
| PUT | `/api/templates/{id}` | 重命名 / 改分组 |
| PUT | `/api/templates/batch/group` | 批量分组 |
| GET | `/api/templates/{id}/usages` | 模板被哪些大楼楼层使用 |
| POST | `/api/templates/{id}/replace` | 替换 SVG（可带新 rooms） |
| POST | `/api/templates/{id}/labeled-diagram` | 上传底图 |
| DELETE | `/api/templates/{id}` | 删除（被使用时返回 409） |
| GET/POST/PUT/DELETE | `/api/floor-groups` | 楼层分组 CRUD |
| POST/GET | `/api/configs/json` `/api/configs/{id}` | 配置 JSON 导入 / 读取 |
| GET | `/uploads/*` | 模板与底图静态文件 |

## 编辑配置 JSON 结构（buildings.config）

```json
{
  "version": 1,
  "floorGap": 8,
  "floorThickness": 3.5,
  "roomOpacity": 1,
  "showRoomNameLabels": true,
  "viewScale": 1,
  "cameraState": { "position": {"x":0,"y":0,"z":0}, "target": {"x":0,"y":0,"z":0}, "zoom": 1 },
  "floorCameraStates": { "1": { } },
  "floors": [
    {
      "level": 1,
      "templateId": "模板ID",
      "name": "F1",
      "thickness": 3.5,
      "viewLocked": false,
      "customData": "",
      "tags": [
        {
          "id": "uuid",
          "label": "标注名称",
          "statusId": "状态key",
          "groupId": "分组key",
          "customData": "自定义JSON字符串",
          "locked": false,
          "position": {"x": 0, "y": 0, "z": 0}
        }
      ]
    }
  ],
  "statuses": [{ "key": "normal", "name": "正常", "color": "#94a3b8" }],
  "groups":   [{ "key": "group-a", "name": "分组 A", "color": "#a78bfa" }],
  "overrides": { "1": { "room-1": { "id": "", "name": "", "statusId": "", "groupId": "", "thickness": 0.5, "customData": "", "showLabelName": true } } }
}
```

## License

[MIT](./LICENSE)
