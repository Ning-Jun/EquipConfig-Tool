<template>
  <div class="max-w-6xl mx-auto px-6 py-6 space-y-4">
    <DrawingNavTabs />
    <div class="flex items-center justify-between">
      <h2 class="text-lg font-bold text-slate-800">模板配置</h2>
      <div class="flex items-center gap-2">
        <el-input
          v-model="searchName"
          clearable
          placeholder="请输入模板名称"
          size="small"
          class="w-56"
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-button size="small" @click="handleSearch">搜索</el-button>
        <el-button
          type="primary"
          size="small"
          :disabled="!selectedTemplates.length"
          @click="openBatchGroupDialog"
        >
          批量分组
        </el-button>
        <el-button
          type="danger"
          size="small"
          :disabled="!selectedTemplates.length"
          @click="openBatchDeleteDialog"
        >
          批量删除
        </el-button>
        <el-button type="primary" size="small" @click="openUploadDialog">
          上传 SVG 模板
        </el-button>
      </div>
    </div>

    <el-table :data="templates" stripe @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="48" />
      <el-table-column prop="name" label="名称" min-width="200" />
      <el-table-column prop="id" label="ID" min-width="200" />
      <el-table-column prop="source" label="来源" width="120" />
      <el-table-column label="模板存放地址" min-width="320" show-overflow-tooltip>
        <template #default="scope">
          {{ scope.row.templateStorageUrl || '—' }}
        </template>
      </el-table-column>
      <el-table-column prop="groupName" label="所属分组" min-width="160">
        <template #default="scope">
          {{ scope.row.groupName || '—' }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="360" fixed="right">
        <template #default="scope">
          <el-button type="primary" link size="small" @click="viewTemplate(scope.row)">查看</el-button>
          <el-button type="primary" link size="small" @click="downloadTemplate(scope.row)">下载模板</el-button>
          <el-button type="primary" link size="small" @click="openLabeledDiagramDialog(scope.row)">
            上传底图
          </el-button>
          <el-button type="primary" link size="small" @click="openEditDialog(scope.row)">重命名</el-button>
          <el-button type="primary" link size="small" @click="openReplaceDialog(scope.row)">替换</el-button>
          <el-button type="danger" link size="small" @click="deleteTemplate(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>

  <el-dialog v-model="infoVisible" title="提示" width="420px">
    <div class="text-sm text-slate-700 whitespace-pre-line">{{ infoMessage }}</div>
    <template #footer>
      <el-button type="primary" @click="infoVisible = false">确定</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="confirmVisible" title="确认删除" width="420px">
    <div class="text-sm text-slate-700 whitespace-pre-line">{{ confirmMessage }}</div>
    <template #footer>
      <el-button @click="confirmVisible = false">取消</el-button>
      <el-button type="danger" @click="confirmDelete">删除</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="batchConfirmVisible" title="确认批量删除" width="420px">
    <div class="text-sm text-slate-700 whitespace-pre-line">{{ batchConfirmMessage }}</div>
    <template #footer>
      <el-button @click="batchConfirmVisible = false">取消</el-button>
      <el-button type="danger" @click="confirmBatchDelete">删除</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="batchGroupVisible" title="批量设置分组" width="420px">
    <el-form label-position="top">
      <el-form-item label="目标分组">
        <el-select v-model="batchGroupId" placeholder="请选择分组" class="w-full" filterable>
          <el-option v-for="g in floorGroups" :key="g.id" :label="g.name" :value="g.id" />
        </el-select>
      </el-form-item>
      <div class="text-xs text-slate-500">
        将更新 {{ selectedTemplates.length }} 个模板的分组。
      </div>
    </el-form>
    <template #footer>
      <el-button @click="batchGroupVisible = false">取消</el-button>
      <el-button type="primary" :disabled="!batchGroupId" @click="confirmBatchGroup">确定</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="uploadVisible" title="上传 SVG 模板（可多选）" width="520px">
    <el-form label-position="top" class="space-y-3">
      <el-form-item label="选择分组">
        <el-select v-model="selectedGroupId" placeholder="请选择分组" class="w-full" filterable>
          <el-option v-for="g in floorGroups" :key="g.id" :label="g.name" :value="g.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="选择 SVG 文件（可多选）">
        <input ref="svgInput" type="file" accept=".svg" multiple @change="handleSvgUpload" />
      </el-form-item>
      <div v-if="selectedFileName" class="text-xs text-slate-500">已选择：{{ selectedFileName }}</div>
    </el-form>
    <template #footer>
      <el-button @click="uploadVisible = false">取消</el-button>
      <el-button type="primary" :disabled="!selectedGroupId || !selectedFileName" @click="confirmUpload">上传</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="editVisible" title="编辑模板" width="420px">
    <el-form label-position="top" class="space-y-3">
      <el-form-item label="模板名称">
        <el-input v-model="editName" placeholder="请输入模板名称" />
      </el-form-item>
      <el-form-item label="所属分组">
        <el-select v-model="editGroupId" placeholder="请选择分组" class="w-full" filterable>
          <el-option v-for="g in floorGroups" :key="g.id" :label="g.name" :value="g.id" />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="editVisible = false">取消</el-button>
      <el-button type="primary" :disabled="!editGroupId" @click="confirmEdit">保存</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="replaceVisible" title="替换模板" width="520px">
    <div class="space-y-3">
      <div class="text-sm text-slate-700">正在替换：{{ replaceRow?.name }} ({{ replaceRow?.id }})</div>
      <div class="text-xs text-amber-600" v-if="replaceUsages.length">
        以下楼层使用了该模板，替换后其绑定数据将被清空：
        <ul class="list-disc pl-5 mt-1 space-y-1">
          <li v-for="u in replaceUsages" :key="`${u.buildingId}-${u.floorLevel}`">
            {{ u.buildingName || u.buildingId }} - F{{ u.floorLevel }}
          </li>
        </ul>
      </div>
      <div class="text-sm text-slate-700">选择新的 SVG 文件：</div>
      <input type="file" accept=".svg" @change="handleReplaceFile" />
      <div class="text-xs text-slate-500" v-if="replaceFile">{{ replaceFile.name }}</div>
    </div>
    <template #footer>
      <el-button @click="replaceVisible = false">取消</el-button>
      <el-button type="primary" :disabled="!replaceFile" @click="confirmReplace">确定替换</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="labeledDiagramVisible" title="上传底图" width="520px">
    <el-form label-position="top" class="space-y-3">
      <el-form-item label="模板">
        <div class="text-sm text-slate-700">
          {{ labeledDiagramRow?.name || '-' }} ({{ labeledDiagramRow?.id || '-' }})
        </div>
      </el-form-item>
      <el-form-item label="选择文件">
        <input
          ref="labeledDiagramInput"
          type="file"
          accept=".svg,image/*"
          @change="handleLabeledDiagramFileChange"
        />
      </el-form-item>
      <div class="text-xs text-slate-500">
        支持上传图片、SVG 等文件。
      </div>
      <div v-if="labeledDiagramFile" class="text-xs text-slate-500">
        已选择：{{ labeledDiagramFile.name }}
      </div>
    </el-form>
    <template #footer>
      <el-button @click="labeledDiagramVisible = false">取消</el-button>
      <el-button type="primary" :disabled="!labeledDiagramFile" @click="confirmUploadLabeledDiagram">
        确定
      </el-button>
    </template>
  </el-dialog>

  <el-dialog
      v-model="previewVisible"
      :title="previewTitle"
      width="82vw"
      top="20px"
      class="svg-preview-dialog"
  >
    <div class="h-[75vh] flex flex-col gap-3 overflow-hidden">
      <div class="text-xs text-slate-500">
        <div>ID: {{ previewId }}</div>
        <div v-if="previewSource">来源: {{ previewSource }}</div>
      </div>
      <div
          v-if="previewUrl"
          class="border border-slate-200 rounded-xl bg-slate-50 flex-1 min-h-0 overflow-hidden"
      >
        <div v-if="previewLoading" class="w-full h-full flex items-center justify-center text-sm text-slate-500">
          正在加载 SVG...
        </div>
        <div v-else-if="previewError" class="w-full h-full flex items-center justify-center text-sm text-red-500">
          {{ previewError }}
        </div>
        <div v-else class="svg-preview-content w-full h-full" v-html="previewSvgMarkup" />
      </div>
      <div v-else class="text-sm text-slate-600">该模板没有可预览的 SVG 文件。</div>
    </div>
    <template #footer>
      <el-button type="primary" @click="previewVisible = false">关闭</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import '@/styles/drawing.css';
import { onMounted, ref } from 'vue';
import DrawingNavTabs from './DrawingNavTabs.vue';
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js';
import {
  listTemplates,
  uploadTemplatesBatch,
  deleteTemplate as apiDeleteTemplate,
  updateTemplate,
  batchAssignTemplateGroup,
  getTemplateUsages,
  replaceTemplate,
  uploadTemplateLabeledDiagram
} from '@/api/templates';
import { listFloorGroups } from '@/api/floorGroups';

const templates = ref([]);
const searchName = ref('');
const svgInput = ref(null);
const infoVisible = ref(false);
const infoMessage = ref('');
const confirmVisible = ref(false);
const confirmMessage = ref('');
const confirmRow = ref(null);
const uploadVisible = ref(false);
const selectedFile = ref(null);
const selectedFileName = ref('');
const selectedFiles = ref(null);
const selectedTemplates = ref([]);
const batchConfirmVisible = ref(false);
const batchConfirmMessage = ref('');
const batchGroupVisible = ref(false);
const batchGroupId = ref('');
const editVisible = ref(false);
const editName = ref('');
const editRow = ref(null);
const editGroupId = ref('');
const floorGroups = ref([]);
const selectedGroupId = ref('');
const replaceVisible = ref(false);
const replaceFile = ref(null);
const replaceRow = ref(null);
const replaceUsages = ref([]);
const labeledDiagramVisible = ref(false);
const labeledDiagramRow = ref(null);
const labeledDiagramFile = ref(null);
const labeledDiagramInput = ref(null);
const previewVisible = ref(false);
const previewTitle = ref('');
const previewUrl = ref('');
const previewSvgMarkup = ref('');
const previewLoading = ref(false);
const previewError = ref('');
const previewId = ref('');
const previewSource = ref('');

function openUploadDialog() {
  selectedFile.value = null;
  selectedFiles.value = null;
  selectedFileName.value = '';
  selectedGroupId.value = '';
  uploadVisible.value = true;
}

async function loadTemplates() {
  try {
    const name = searchName.value.trim();
    const rows = await listTemplates(name ? { name } : undefined);
    templates.value = (Array.isArray(rows) ? rows : []).map((row) => ({
      ...row,
      templateStorageUrl: resolveTemplateStorageUrl(row?.templateStorageUrl || row?.svgUrl || '')
    }));
    selectedTemplates.value = [];
  } catch (error) {
    // ignore
  }
}

function handleSearch() {
  loadTemplates();
}

async function loadFloorGroupsList() {
  try {
    const rows = await listFloorGroups();
    floorGroups.value = Array.isArray(rows) ? rows : [];
  } catch (e) {
    // ignore
  }
}

function normalizeSvgShapes(shapesData) {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;

  shapesData.forEach((item) => {
    item.points.forEach((point) => {
      minX = Math.min(minX, point.x);
      minY = Math.min(minY, point.y);
      maxX = Math.max(maxX, point.x);
      maxY = Math.max(maxY, point.y);
    });
    (item.holes || []).forEach((hole) => {
      hole.forEach((point) => {
        minX = Math.min(minX, point.x);
        minY = Math.min(minY, point.y);
        maxX = Math.max(maxX, point.x);
        maxY = Math.max(maxY, point.y);
      });
    });
  });

  const scale = 40 / Math.max(maxX - minX, maxY - minY, 1);
  const cx = (minX + maxX) / 2;
  const cy = (minY + maxY) / 2;

  return shapesData.map((item) => ({
    id: item.id,
    points: item.points.map((p) => [(p.x - cx) * scale, (p.y - cy) * scale]),
    holes: (item.holes || []).map((hole) => hole.map((p) => [(p.x - cx) * scale, (p.y - cy) * scale]))
  }));
}

function toValidPoints(points) {
  if (!Array.isArray(points)) return [];
  return points.filter((p) => p && Number.isFinite(p.x) && Number.isFinite(p.y));
}

function extractShapesData(svgText, fileName) {
  const loader = new SVGLoader();
  const svgData = loader.parse(svgText);
  const shapesData = [];

  (svgData.paths || []).forEach((path, pathIndex) => {
    let shapes = [];
    try {
      shapes = SVGLoader.createShapes(path) || [];
    } catch (err) {
      return;
    }

    const rawId = path.userData?.node?.id || path.userData?.style?.id || null;
    shapes.forEach((shape, shapeIndex) => {
      const points = toValidPoints(shape?.getPoints?.(64));
      const holes = (shape?.holes || [])
        .map((hole) => toValidPoints(hole?.getPoints?.(64)))
        .filter((holePoints) => holePoints.length >= 3);

      if (points.length < 3) return;

      const id = rawId || `shape-${pathIndex + 1}-${shapeIndex + 1}`;
      shapesData.push({ id, points, holes });
    });
  });

  if (!shapesData.length) {
    throw new Error(`文件 ${fileName} 未发现有效闭合路径`);
  }
  return shapesData;
}

function resolveTemplateStorageUrl(url) {
  if (!url) return '';
  try {
    const parsed = new URL(url, window.location.origin);
    if (window.location.protocol === 'https:' && parsed.protocol === 'http:') {
      if (parsed.host === window.location.host) {
        parsed.protocol = 'https:';
      } else if (parsed.pathname.startsWith('/uploads/')) {
        return `${window.location.origin}${parsed.pathname}${parsed.search}${parsed.hash}`;
      }
    }
    return parsed.href;
  } catch (error) {
    return url;
  }
}

function downloadTemplate(row) {
  const url = row?.templateStorageUrl || resolveTemplateStorageUrl(row?.svgUrl || '');
  if (!url) {
    infoMessage.value = `模板: ${row?.name || row?.id || '-'}\n暂无可下载的 SVG 文件`;
    infoVisible.value = true;
    return;
  }
  const safeName = (row?.name || row?.id || 'template').replace(/[\\/:*?"<>|]+/g, '_');
  const link = document.createElement('a');
  link.href = `${url}${url.includes('?') ? '&' : '?'}t=${Date.now()}`;
  link.download = `${safeName}.svg`;
  link.rel = 'noopener';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

async function viewTemplate(row) {
  const url = row?.templateStorageUrl || resolveTemplateStorageUrl(row?.svgUrl || '');
  if (!url) {
    infoMessage.value = `模板: ${row.name}\n暂无可预览的 SVG 文件`;
    infoVisible.value = true;
    return;
  }
  const finalUrl = `${url}${url.includes('?') ? '&' : '?'}t=${Date.now()}`;
  previewTitle.value = row.name || row.id || '模板预览';
  previewUrl.value = finalUrl;
  previewSvgMarkup.value = '';
  previewError.value = '';
  previewLoading.value = true;
  previewId.value = row.id || '';
  previewSource.value = row.source || '';
  previewVisible.value = true;
  try {
    const res = await fetch(finalUrl, { cache: 'no-store' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const text = await res.text();
    if (!/<svg[\s>]/i.test(text)) throw new Error('Not SVG');
    previewSvgMarkup.value = text;
  } catch (e) {
    previewError.value = 'SVG 加载失败';
  } finally {
    previewLoading.value = false;
  }
}

function handleSelectionChange(selection) {
  selectedTemplates.value = selection || [];
}

function openBatchDeleteDialog() {
  const count = selectedTemplates.value.length;
  if (!count) return;
  batchConfirmMessage.value = `确认删除选中的 ${count} 个模板吗？`;
  batchConfirmVisible.value = true;
}

function openBatchGroupDialog() {
  if (!selectedTemplates.value.length) return;
  batchGroupId.value = '';
  batchGroupVisible.value = true;
}

function handleSvgUpload(event) {
  const files = event.target.files;
  if (!files || !files.length) return;
  selectedFiles.value = files;
  selectedFile.value = files[0];
  selectedFileName.value = Array.from(files)
    .map((f) => f.name)
    .join('，');
}

async function confirmUpload() {
  const files = selectedFiles.value || (selectedFile.value ? [selectedFile.value] : []);
  if (!files.length) {
    infoMessage.value = '请选择 SVG 文件';
    infoVisible.value = true;
    return;
  }
  if (!selectedGroupId.value) {
    infoMessage.value = '请选择分组';
    infoVisible.value = true;
    return;
  }

  try {
    const roomsMap = {};
    const fileList = Array.from(files);
    for (const [index, file] of fileList.entries()) {
      const text = await file.text();
      const shapesData = extractShapesData(text, file.name);
      const normalized = normalizeSvgShapes(shapesData);
      roomsMap[String(index)] = normalized;
      roomsMap[file.name] = normalized;
    }

    const formData = new FormData();
    fileList.forEach((file, index) => formData.append(`files[${index}]`, file));
    formData.append('roomsMap', JSON.stringify(roomsMap));
    formData.append('groupId', selectedGroupId.value);

    await uploadTemplatesBatch(formData);
    await loadTemplates();
    uploadVisible.value = false;
    selectedFile.value = null;
    selectedFiles.value = null;
    selectedFileName.value = '';
    if (svgInput.value) {
      svgInput.value.value = '';
    }
  } catch (error) {
    infoMessage.value = error?.message || '上传失败';
    infoVisible.value = true;
  }
}

function openEditDialog(row) {
  editRow.value = row;
  editName.value = row?.name || '';
  editGroupId.value = row?.groupId || '';
  editVisible.value = true;
}

async function confirmEdit() {
  const row = editRow.value;
  if (!row) return;
  const name = editName.value.trim();
  if (!name) {
    infoMessage.value = '模板名称不能为空';
    infoVisible.value = true;
    return;
  }
  if (!editGroupId.value) {
    infoMessage.value = '请选择分组';
    infoVisible.value = true;
    return;
  }
  try {
    await updateTemplate(row.id, { name, groupId: editGroupId.value || null });
    await loadTemplates();
    editVisible.value = false;
    editRow.value = null;
  } catch (error) {
    infoMessage.value = '重命名失败';
    infoVisible.value = true;
  }
}

async function deleteTemplate(row) {
  confirmRow.value = row;
  confirmMessage.value = `确认删除模板 "${row.name}" (${row.id}) 吗？`;
  confirmVisible.value = true;
}

async function confirmDelete() {
  const row = confirmRow.value;
  if (!row) return;
  try {
    await apiDeleteTemplate(row.id);
    await loadTemplates();
  } catch (error) {
    if (error.status === 409 && error.body) {
      const detail = error.body.detail || error.body;
      const details = Array.isArray(detail?.details) ? detail.details : [];
      if (details.length > 0) {
        const message = details
          .slice(0, 5)
          .map((item) => `${item.buildingName || item.buildingId} - F${item.floorLevel}`)
          .join('\n');
        infoMessage.value = `该模板正在使用，禁止删除：\n${message}${details.length > 5 ? '\n...' : ''}`;
        infoVisible.value = true;
        return;
      }
      infoMessage.value = '该模板正在使用，禁止删除。';
      infoVisible.value = true;
      return;
    }
    infoMessage.value = '删除失败';
    infoVisible.value = true;
  } finally {
    confirmVisible.value = false;
    confirmRow.value = null;
  }
}

async function openReplaceDialog(row) {
  replaceRow.value = row;
  replaceFile.value = null;
  replaceUsages.value = [];
  try {
    const usages = await getTemplateUsages(row.id);
    replaceUsages.value = Array.isArray(usages) ? usages : [];
  } catch (e) {
    replaceUsages.value = [];
  }
  replaceVisible.value = true;
}

function openLabeledDiagramDialog(row) {
  labeledDiagramRow.value = row || null;
  labeledDiagramFile.value = null;
  labeledDiagramVisible.value = true;
  if (labeledDiagramInput.value) {
    labeledDiagramInput.value.value = '';
  }
}

function handleLabeledDiagramFileChange(event) {
  const file = event?.target?.files?.[0];
  labeledDiagramFile.value = file || null;
}

function handleReplaceFile(event) {
  const file = event.target.files[0];
  replaceFile.value = file || null;
}

async function confirmReplace() {
  if (!replaceRow.value || !replaceFile.value) return;
  let rooms = null;
  try {
    const text = await replaceFile.value.text();
    const shapesData = extractShapesData(text, replaceFile.value.name);
    rooms = normalizeSvgShapes(shapesData);
  } catch (e) {
    infoMessage.value = e?.message || '替换文件解析失败';
    infoVisible.value = true;
    return;
  }
  const formData = new FormData();
  formData.append('file', replaceFile.value);
  if (Array.isArray(rooms)) {
    formData.append('rooms', JSON.stringify(rooms));
  }
  try {
    await replaceTemplate(replaceRow.value.id, formData);
    await loadTemplates();
    replaceVisible.value = false;
    replaceRow.value = null;
    replaceFile.value = null;
  } catch (e) {
    infoMessage.value = '替换失败';
    infoVisible.value = true;
  }
}

async function confirmUploadLabeledDiagram() {
  const row = labeledDiagramRow.value;
  const file = labeledDiagramFile.value;
  if (!row?.id) return;
  if (!file) {
    infoMessage.value = '请选择要上传的底图文件';
    infoVisible.value = true;
    return;
  }
  const formData = new FormData();
  formData.append('file', file);
  try {
    await uploadTemplateLabeledDiagram(row.id, formData);
    labeledDiagramVisible.value = false;
    labeledDiagramRow.value = null;
    labeledDiagramFile.value = null;
    if (labeledDiagramInput.value) {
      labeledDiagramInput.value.value = '';
    }
    await loadTemplates();
    infoMessage.value = '底图上传成功';
    infoVisible.value = true;
  } catch (error) {
    infoMessage.value = error?.message || '底图上传失败';
    infoVisible.value = true;
  }
}

async function confirmBatchDelete() {
  const targets = [...selectedTemplates.value];
  if (!targets.length) return;
  const blocked = [];
  let failed = 0;
  for (const row of targets) {
    try {
      await apiDeleteTemplate(row.id);
    } catch (error) {
      if (error.status === 409) {
        blocked.push(row.name || row.id);
      } else {
        failed += 1;
      }
    }
  }
  batchConfirmVisible.value = false;
  await loadTemplates();
  if (blocked.length || failed > 0) {
    const lines = [];
    if (blocked.length) {
      lines.push(`被占用无法删除：${blocked.slice(0, 5).join('，')}${blocked.length > 5 ? '...' : ''}`);
    }
    if (failed > 0) {
      lines.push(`删除失败：${failed} 条`);
    }
    infoMessage.value = lines.join('\n');
    infoVisible.value = true;
  }
}

async function confirmBatchGroup() {
  const ids = selectedTemplates.value.map((item) => item.id).filter(Boolean);
  if (!ids.length) return;
  if (!batchGroupId.value) {
    infoMessage.value = '请选择分组';
    infoVisible.value = true;
    return;
  }
  try {
    await batchAssignTemplateGroup({ ids, groupId: batchGroupId.value });
    batchGroupVisible.value = false;
    await loadTemplates();
  } catch (error) {
    infoMessage.value = '批量分组失败';
    infoVisible.value = true;
  }
}

onMounted(() => {
  loadTemplates();
  loadFloorGroupsList();
});
</script>

<style scoped>
:deep(.svg-preview-dialog .el-dialog) {
  max-height: 96vh;
}

:deep(.svg-preview-dialog .el-dialog__body) {
  overflow: hidden;
}

:deep(.svg-preview-content) {
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

:deep(.svg-preview-content svg) {
  width: 100% !important;
  height: 100% !important;
  max-width: 100%;
  max-height: 100%;
  display: block;
  overflow: hidden;
}
</style>
