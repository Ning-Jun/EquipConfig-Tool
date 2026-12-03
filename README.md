# EquipConfig-Tool（FloorPlan Studio）— 楼层图纸 3D 配置工具

面向 **楼宇自控 / 暖通空调（HVAC）等楼宇系统项目** 的楼层图纸配置工具：设计师先用 SVG 画出楼层平面图（户型/分区），导入本工具后自动生成 **Three.js 3D 楼体**，随后在 3D 页面上对每个空间进行属性配置（名称/状态/分组/自定义数据），并以**标注点位**的方式标记楼层设备位置与信息，最终可导出配置 JSON / GLTF 模型，供上层系统或展示端使用。

> 本工具是纯图纸能力，**不绑定任何具体业务系统**：设备标注为自定义点位（名称、状态色、分组、自定义 JSON），由使用方自行约定语义。

- 前端：Vue 3 + Vite + Element Plus + Tailwind CSS + Three.js
- 后端：Python FastAPI + SQLite（零外部依赖，开箱即用）

## 典型场景

1. 暖通/楼控项目需要按楼层展示设备（空调末端、传感器、阀门等）的位置与状态 → 用本工具建模并打点。
2. 设计院/装修方已有楼层 SVG 平面图 → 直接导入，快速生成可交互的 3D 楼体。
3. 需要一份结构化的"楼层—空间—设备点位"配置 JSON，供大屏、数字孪生或运维平台消费。

## 功能一览

| 模块 | 说明 |
| --- | --- |
| 大楼列表 | 大楼 CRUD、排序、复制、JSON 配置导入/导出、删除前备份下载 |
| 模板配置 | SVG 模板上传（前端解析出 rooms 多边形轮廓）、重命名、分组、替换、底图上传、占用检查 |
| 楼层分组 | 模板分组的增删改查，便于按项目/楼栋归类楼层 SVG |
| 基础配置 | 状态/分组定义（决定标注与空间颜色）、默认层数、层间距、楼板厚度、透明度、缩放 |
| 3D 编辑器 | 楼层堆叠建模、空间拾取与属性覆盖、设备标注点位（添加/拖拽/锁定/楼层间复制）、每层与整楼相机视角、GLTF 导出 |
| 查看器 | 整楼查看、单层详情（只读标注、空间名称开关） |
| 使用说明 | 应用内置图文使用指南（`/guide` 路由，顶部导航"使用说明"页签） |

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

## 五分钟上手（标准工作流）

```
画 SVG 楼层平面图 → 上传模板 → 新建大楼 → 编辑器生成 3D → 空间配置 + 设备打点 → 保存/导出
```

1. **楼层分组**：新建分组（可选，用于归类不同项目/楼栋的楼层 SVG）。
2. **模板配置**：上传楼层 SVG（每个楼层一张；图形元素带 `id` 即可作为空间标识），工具自动解析出房间多边形轮廓与洞口。
3. **大楼列表**：新建大楼，进入 3D 编辑器。
4. **编辑器**：为每一层选择模板 → 自动堆叠生成 3D 楼体 → 点击空间配置名称/状态/分组/自定义数据 → 切换"添加标注"模式放置设备点位（拖拽调整位置、锁定、可跨楼层复制）→ 保存。
5. **查看/导出**：从大楼列表"查看立体图"进入查看器；单层详情通过 `/floor-detail?id=xxx&level=n` 访问；可导出配置 JSON 与 GLTF 模型。

更详细的操作说明（含 SVG 绘制规范、标注字段说明、常见问题）见 **[docs/USAGE.md](./docs/USAGE.md)**，应用内也有同内容的"使用说明"页面。

## 楼层 SVG 绘制要求

- 每个 SVG 对应一个楼层平面；房间/分区用**闭合图形**（`<path>` / `<rect>` / `<polygon>`）表达，需要有填充色。
- 每个空间图形设置唯一的 `id`（如 `room-101`），该 id 会作为空间标识贯穿配置 JSON。
- 洞口（如中庭、天井）用带洞的 path（fill-rule 子路径）表达即可，解析时自动识别。
- 建议坐标系：1 单位 ≈ 1 米，比例失真可在编辑器内通过缩放/层间距参数校正。

## 核心 API 一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET/POST | `/api/buildings` | 大楼列表 / 新建 |
| GET/PUT/DELETE | `/api/buildings/{id}` | 详情 / 更新（名称、排序等）/ 删除 |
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
          "label": "设备标注名称",
          "statusId": "状态key",
          "groupId": "分组key",
          "customData": "自定义JSON字符串（如设备编号、型号等，由使用方约定）",
          "locked": false,
          "position": {"x": 0, "y": 0, "z": 0}
        }
      ]
    }
  ],
  "statuses": [{ "key": "normal", "name": "正常", "color": "#94a3b8" }],
  "groups":   [{ "key": "ahu", "name": "空调机组", "color": "#a78bfa" }],
  "overrides": { "1": { "room-101": { "id": "", "name": "", "statusId": "", "groupId": "", "thickness": 0.5, "customData": "", "showLabelName": true } } }
}
```

## 目录结构

```
EquipConfig-Tool/
├── frontend/               # Vue 3 前端
│   ├── src/
│   │   ├── api/            # 请求封装与接口定义
│   │   ├── components/drawing/
│   │   │   └── FloorConfigurator.vue   # 核心 3D 图纸组件（编辑/查看复用）
│   │   ├── views/          # 大楼列表 / 模板配置 / 分组 / 基础配置 / 编辑器 / 查看器 / 使用说明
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
└── docs/
    ├── REQUIREMENTS.md     # 独立需求说明
    └── USAGE.md            # 详细使用说明
```

## License

[MIT](./LICENSE)
