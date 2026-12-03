<div align="center">

# EquipConfig-Tool · FloorPlan Studio

**楼层图纸 3D 配置工具 / SVG Floor Plan → 3D Building Configurator**

[中文](#中文) · [English](#english)

Vue 3 + Vite + Element Plus + Tailwind CSS + Three.js · Python FastAPI + SQLite

</div>

---

<a id="中文"></a>

## 中文

面向 **楼宇自控 / 暖通空调（HVAC）等楼宇系统项目** 的楼层图纸配置工具：先由设计方用 SVG 画出楼层平面图，导入本工具后自动生成 **Three.js 3D 楼体**，随后在页面上对每个空间进行属性配置（名称 / 状态 / 分组 / 自定义数据），并以**标注点位**的方式标记该楼层的设备位置与信息，最终可导出配置 JSON / GLTF 模型，供上层系统或展示端使用。

> 本工具只提供纯图纸能力，**不绑定任何具体业务系统**：设备标注为自定义点位（名称、状态色、分组、自定义 JSON），语义由使用方自行约定。

### 适用场景

- 暖通 / 楼控项目按楼层展示空调末端、传感器、阀门等设备的位置与状态
- 设计院 / 装修方已有楼层 SVG 平面图，需要快速生成可交互的 3D 楼体
- 需要一份结构化的「楼层 — 空间 — 设备点位」配置 JSON，供大屏、数字孪生或运维平台消费

### 功能一览

| 模块 | 说明 |
| --- | --- |
| 大楼列表 | 大楼 CRUD、排序、复制、JSON 配置导入 / 导出、删除前备份下载 |
| 模板配置 | SVG 模板上传（前端解析出 rooms 多边形轮廓）、重命名、分组、替换、底图上传、占用检查 |
| 楼层分组 | 模板分组的增删改查，按项目 / 楼栋归类楼层 SVG |
| 基础配置 | 状态 / 分组定义（决定标注与空间颜色）、默认层数、层间距、楼板厚度、透明度、缩放 |
| 3D 编辑器 | 楼层堆叠建模、空间拾取与属性覆盖、设备标注点位（添加 / 拖拽 / 锁定 / 跨楼层复制）、每层与整楼相机视角、GLTF 导出 |
| 查看器 | 整楼查看、单层详情（只读标注、空间名称开关） |
| 使用说明 | 应用内置图文指南（顶部「使用说明」页签 / `/#/guide`） |

### 快速开始

```bash
# 1. 后端（FastAPI + SQLite）
cd server
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000               # 接口文档 http://127.0.0.1:8000/docs

# 2. 前端（另开终端）
cd frontend
npm install
npm run dev                                       # http://localhost:5180
```

开发模式下 Vite 已把 `/api` 与 `/uploads` 代理到 `http://127.0.0.1:8000`（可用环境变量 `FLOORPLAN_API_TARGET` 覆盖）。生产构建：`npm run build`。数据库与上传目录在首次启动时自动创建。

### 使用方式（图文）

**第 1 步 · 准备楼层 SVG。** 每个楼层一张 SVG，房间 / 分区用闭合且带填充的图形表达，最好给每个图形一个唯一 `id`。项目自带演示文件 [`examples/9-3-30F.svg`](./examples/9-3-30F.svg)（25 个空间轮廓，无 id 时会自动生成 `shape-N`），可直接上传体验。

![楼层 SVG 平面图示例](docs/images/00-svg-plan.png)

**第 2 步 · 上传模板。** 「模板配置」页可多选批量上传 SVG，前端自动解析房间轮廓；支持重命名、改分组、替换图纸、上传底图、占用检查。

![模板配置页](docs/images/02-templates.png)

**第 3 步 · 新建大楼。** 「大楼列表」页新建大楼后进入编辑器；列表支持复制大楼、导入 / 导出配置 JSON。

![大楼列表页](docs/images/01-buildings.png)

**第 4 步 · 生成 3D 楼体并配置。** 编辑器内逐层选择模板，自动拉伸堆叠成 3D 楼；点击空间可覆盖名称 / 状态 / 分组 / 自定义 JSON；顶部可调整层间距、楼板厚度、透明度。

![3D 编辑器：五层楼体与空间状态色](docs/images/03-editor-3d.png)

**第 5 步 · 设备打点。** 切换到「添加标注」模式，在楼层平面点击放置点位；编辑面板设置名称、状态色、分组、自定义 JSON（如设备编号）与锁定；标注可拖拽、可跨楼层复制（适合标准层）。

![单层标注：AHU / VAV / 温湿度传感器点位](docs/images/05-floor-tags.png)

**第 6 步 · 查看与集成。** 单层详情 `/#/floor-detail?id=<大楼ID>&level=<层数>` 只读展示空间名称与标注，适合 iframe 嵌入上层系统；整楼查看从大楼列表进入。应用内「使用说明」页也提供同样的操作指南。

![单层详情：空间名称 + 设备标注](docs/images/07-floor-detail.png)

![应用内置使用说明页](docs/images/06-guide.png)

更完整的操作说明见 **[docs/USAGE.md](./docs/USAGE.md)**（SVG 绘制规范、配置字段、FAQ）。

### 楼层 SVG 绘制要求

- 房间 / 分区用**闭合且有填充**的 `<path>` / `<rect>` / `<polygon>`，建议每个图形设置唯一 `id`（如 `room-101`），该 id 会作为空间标识贯穿配置 JSON
- 洞口（中庭 / 天井）用带洞 path 表达，解析时自动识别
- 建议 1 单位 ≈ 1 米；比例失真可在编辑器内通过缩放、层间距参数校正
- 只有描边、无填充的线条不会被视为空间

最小示例：

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60">
  <path id="room-101" fill="#dbeafe" d="M0,0 L45,0 L45,55 L0,55 Z"/>
  <path id="room-102" fill="#fce7f3" d="M55,0 L100,0 L100,55 L55,55 Z"/>
</svg>
```

### 核心 API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET/POST | `/api/buildings` | 大楼列表 / 新建 |
| GET/PUT/DELETE | `/api/buildings/{id}` | 详情 / 更新 / 删除 |
| PUT | `/api/buildings/{id}/config` | 保存整楼编辑配置 JSON |
| GET | `/api/templates` | 模板列表（含 rooms） |
| POST | `/api/templates/svg`，`/api/templates/svg/batch` | 上传模板（含解析结果） |
| PUT | `/api/templates/{id}`，`/api/templates/batch/group` | 重命名 / 改分组 / 批量分组 |
| GET | `/api/templates/{id}/usages` | 模板被哪些楼层使用 |
| POST | `/api/templates/{id}/replace`，`/api/templates/{id}/labeled-diagram` | 替换 SVG / 上传底图 |
| DELETE | `/api/templates/{id}` | 删除（被使用时返回 409） |
| GET/POST/PUT/DELETE | `/api/floor-groups` | 楼层分组 CRUD |
| POST/GET | `/api/configs/json`，`/api/configs/{id}` | 配置 JSON 导入 / 读取 |
| GET | `/uploads/*` | 模板与底图静态文件 |

### 配置 JSON 结构（buildings.config）

```json
{
  "version": 1,
  "floorGap": 180,
  "floorThickness": 6,
  "roomOpacity": 0.92,
  "showRoomNameLabels": true,
  "viewScale": 1,
  "cameraState": { "position": {"x":0,"y":1700,"z":1900}, "target": {"x":0,"y":400,"z":0}, "zoom": 1 },
  "floorCameraStates": { "4": { } },
  "floors": [
    {
      "level": 4, "templateId": "模板ID", "name": "30F", "thickness": 6,
      "tags": [
        {
          "id": "uuid", "label": "AHU-01 空调机组",
          "statusId": "running", "groupId": "ahu",
          "customData": "{\"deviceId\":\"AHU-30-01\"}",
          "showLabelName": true, "locked": false,
          "position": {"x": 180, "y": 552, "z": -120}
        }
      ]
    }
  ],
  "statuses": [{ "key": "running", "name": "运行", "color": "#22c55e" }],
  "groups":   [{ "key": "ahu", "name": "空调机组", "color": "#3b82f6" }],
  "overrides": { "4": { "room-101": { "id": "room-101", "name": "机房", "statusId": "running", "groupId": "ahu", "thickness": 6, "customData": "", "showLabelName": true } } }
}
```

### 目录结构

```
EquipConfig-Tool/
├── frontend/               # Vue 3 前端
│   ├── src/components/drawing/FloorConfigurator.vue   # 核心 3D 图纸组件
│   ├── src/views/          # 列表 / 模板 / 分组 / 基础配置 / 编辑器 / 查看器 / 使用说明
│   ├── src/api/            # 请求封装与接口定义
│   └── vite.config.js      # dev 代理 /api、/uploads → 后端
├── server/                 # FastAPI + SQLite 后端（data/、uploads/ 自动创建）
├── examples/9-3-30F.svg    # 演示用楼层平面图 SVG
├── docs/
│   ├── images/             # README 示例截图
│   ├── USAGE.md            # 详细使用说明
│   └── REQUIREMENTS.md     # 独立需求说明
└── README.md
```

### License

[MIT](./LICENSE)

---

<a id="english"></a>

## English

A floor-plan configuration tool for **BMS / HVAC building projects**: a designer draws an SVG floor plan, imports it here to generate a **Three.js 3D building**, then configures each space (name / status / group / custom data) and places **tag points for equipment**. The result can be exported as configuration JSON or a GLTF model for dashboards, digital twins, or other upstream systems.

> This is a pure drawing tool with **no coupling to any business system**. Equipment tags are custom points (name, status color, group, custom JSON); their meaning is defined by the integrator.

### Use cases

- Show per-floor HVAC equipment (terminals, sensors, valves) and their status on a 3D building
- Turn existing SVG floor plans into interactive 3D building models
- Produce a structured "floor → space → equipment tag" JSON for a visualization or operations platform

### Features

| Module | Description |
| --- | --- |
| Buildings | CRUD, sorting, duplication, config JSON import / export, backup download before delete |
| Templates | SVG upload with automatic room-polygon parsing, rename, grouping, replace, underlay image, usage check |
| Floor groups | CRUD grouping of templates by project / building |
| Base config | Status & group definitions (drive colors), default floor count, floor gap, slab thickness, opacity, scale |
| 3D editor | Extruded floor stacking, room picking & overrides, equipment tags (add / drag / lock / copy across floors), per-floor & whole-building cameras, GLTF export |
| Viewers | Whole-building view, single-floor detail (read-only tags, room-name toggle) |
| In-app guide | Illustrated help page (nav tab "使用说明" / `/#/guide`) |

### Quick start

```bash
# 1. Backend (FastAPI + SQLite)
cd server
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000               # API docs: http://127.0.0.1:8000/docs

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev                                       # http://localhost:5180
```

Vite proxies `/api` and `/uploads` to `http://127.0.0.1:8000` in dev (override with `FLOORPLAN_API_TARGET`). Production build: `npm run build`. The SQLite database and upload folder are created on first run.

### Usage (illustrated)

**1. Prepare the SVG floor plan.** One SVG per floor; rooms are closed, filled shapes, ideally with unique `id`s. A ready-to-use demo file is included: [`examples/9-3-30F.svg`](./examples/9-3-30F.svg) (25 shapes; missing ids are auto-generated as `shape-N`).

![Sample SVG floor plan](docs/images/00-svg-plan.png)

**2. Upload templates.** Batch-upload SVGs on the Templates page; room outlines are parsed in the browser. Rename, regroup, replace a drawing, add an underlay, or check where a template is used.

![Templates page](docs/images/02-templates.png)

**3. Create a building.** On the Buildings page, create a building and open the editor. You can duplicate buildings or import / export config JSON.

![Buildings page](docs/images/01-buildings.png)

**4. Generate the 3D model.** Pick a template for each floor; floors are extruded and stacked. Click any room to override its name / status / group / custom JSON. Global parameters (floor gap, slab thickness, opacity) are at the top of the sidebar.

![3D editor: five stacked floors with room status colors](docs/images/03-editor-3d.png)

**5. Place equipment tags.** Switch to "添加标注" (Add tag) mode and click on the floor plane. Each tag has a name, status color, group, custom JSON (e.g. a device ID), and a lock flag. Tags are draggable and can be copied to other floors (handy for typical floors).

![Floor tags: AHU / VAV / temperature-humidity sensor points](docs/images/05-floor-tags.png)

**6. View & integrate.** The single-floor detail route `/#/floor-detail?id=<buildingId>&level=<floor>` shows read-only room names and tags — ideal for embedding via iframe. A whole-building viewer is available from the Buildings page. An illustrated in-app guide mirrors these steps.

![Single-floor detail with room names and tags](docs/images/07-floor-detail.png)

![In-app usage guide](docs/images/06-guide.png)

Full instructions (SVG authoring rules, config fields, FAQ): **[docs/USAGE.md](./docs/USAGE.md)**.

### SVG authoring rules

- Use **closed, filled** `<path>` / `<rect>` / `<polygon>` shapes; give each a unique `id` (e.g. `room-101`) — it becomes the space key in the config JSON
- Voids (atriums) are supported via paths with holes
- 1 unit ≈ 1 meter is recommended; adjust scale / floor gap in the editor if distorted
- Stroke-only lines (no fill) are not treated as spaces

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60">
  <path id="room-101" fill="#dbeafe" d="M0,0 L45,0 L45,55 L0,55 Z"/>
  <path id="room-102" fill="#fce7f3" d="M55,0 L100,0 L100,55 L55,55 Z"/>
</svg>
```

### API & config JSON

The REST API is plain JSON (FastAPI). Key endpoints: `/api/buildings`, `/api/buildings/{id}/config`, `/api/templates`, `/api/templates/svg`, `/api/templates/{id}/replace`, `/api/floor-groups`, `/api/configs/json`, and static `/uploads/*`. Full endpoint table and the `buildings.config` JSON schema are documented in the [Chinese section above](#中文) and in `docs/USAGE.md`.

### Project layout

```
EquipConfig-Tool/
├── frontend/               # Vue 3 frontend (FloorConfigurator.vue is the core 3D component)
├── server/                 # FastAPI + SQLite backend (data/ and uploads/ are gitignored)
├── examples/9-3-30F.svg    # Demo floor-plan SVG
├── docs/images/            # README screenshots
├── docs/USAGE.md           # Detailed usage guide
└── docs/REQUIREMENTS.md    # Requirements
```

### License

[MIT](./LICENSE)
