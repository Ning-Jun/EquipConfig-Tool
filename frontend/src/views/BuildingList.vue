<template>
  <div class="max-w-6xl mx-auto px-6 py-6 space-y-4">
    <DrawingNavTabs />
    <div class="flex items-center justify-between">
      <h2 class="text-lg font-bold text-slate-800">大楼列表</h2>
      <div class="flex items-center gap-2">
        <el-button
          type="danger"
          size="small"
          :disabled="!selectedBuildings.length"
          @click="openBatchDeleteDialog"
        >
          批量删除
        </el-button>
        <el-button type="success" size="small" @click="openImportDialog">导入 JSON</el-button>
        <el-button type="primary" size="small" @click="openCreateDialog">新建大楼</el-button>
      </div>
    </div>

    <el-table :data="buildings" stripe class="w-full" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="48" />
      <el-table-column prop="name" label="名称" min-width="180" />
      <el-table-column prop="sort" label="排序" width="90" />
      <el-table-column prop="id" label="ID" min-width="180" />
      <el-table-column prop="updated_at" label="更新时间" min-width="160" />
      <el-table-column label="是否推送" width="110">
        <template #default="scope">
          <el-switch
            v-model="scope.row.published"
            :loading="publishingId === scope.row.id"
            @change="handlePublishedChange(scope.row)"
          />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="270">
        <template #default="scope">
          <el-button type="primary" link size="small" @click="openRenameDialog(scope.row)">
            重命名
          </el-button>
          <el-button type="primary" link size="small" @click="openCopyDialog(scope.row)">
            复制
          </el-button>
          <el-button type="primary" link size="small" @click="editBuilding(scope.row)">
            编辑
          </el-button>
          <el-button type="primary" link size="small" @click="viewBuilding(scope.row)">
            查看立体图
          </el-button>
          <el-button type="danger" link size="small" @click="deleteBuilding(scope.row)">
            删除
          </el-button>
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
      <el-checkbox v-model="downloadConfigBeforeDelete" class="mt-4">是否下载 JSON 配置</el-checkbox>
      <template #footer>
        <el-button @click="confirmVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmDelete">删除</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="batchConfirmVisible" title="确认批量删除" width="420px">
      <div class="text-sm text-slate-700 whitespace-pre-line">{{ batchConfirmMessage }}</div>
      <el-checkbox v-model="downloadConfigBeforeBatchDelete" class="mt-4">是否下载 JSON 配置</el-checkbox>
      <template #footer>
        <el-button @click="batchConfirmVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmBatchDelete">删除</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="copyConfirmVisible" title="确认复制" width="420px">
      <div class="text-sm text-slate-700 whitespace-pre-line">{{ copyConfirmMessage }}</div>
      <template #footer>
        <el-button :disabled="copying" @click="copyConfirmVisible = false">取消</el-button>
        <el-button type="primary" :loading="copying" @click="confirmCopy">确认复制</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="createVisible" title="新建大楼" width="420px">
      <el-form label-position="top">
        <el-form-item label="大楼名称" required>
          <el-input v-model="newBuildingName" placeholder="请输入大楼名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="createBuilding">创建</el-button>
      </template>
  </el-dialog>

  <input
    ref="importFileInput"
    type="file"
    accept=".json,application/json"
    class="hidden"
    @change="handleImportFileChange"
  />

  <el-dialog v-model="importVisible" title="导入 JSON 并新建大楼" width="420px">
    <el-form label-position="top">
      <el-form-item label="配置文件" required>
        <div class="flex items-center gap-2 w-full">
          <el-button size="small" @click="importFileInput?.click()">选择 JSON 文件</el-button>
          <span class="text-xs text-slate-500 truncate">{{ importFileName || '未选择文件' }}</span>
        </div>
      </el-form-item>
      <el-form-item label="大楼名称" required>
        <el-input v-model="importBuildingName" placeholder="请输入新大楼名称" />
      </el-form-item>
      <div class="text-xs text-slate-500 mb-2">
        楼层、空间与标注将使用 JSON 配置中的信息。
      </div>
    </el-form>
    <template #footer>
      <el-button :disabled="importing" @click="importVisible = false">取消</el-button>
      <el-button type="success" :loading="importing" @click="confirmImport">导入并创建</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="renameVisible" title="重命名大楼" width="420px">
      <el-form label-position="top">
        <el-form-item label="新名称">
          <el-input v-model="renameName" placeholder="请输入新的大楼名称" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="renameSort" :min="0" :step="1" class="w-full" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="renameVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmRename">保存</el-button>
      </template>
  </el-dialog>
</template>

<script setup>
import '@/styles/drawing.css';
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import DrawingNavTabs from './DrawingNavTabs.vue';
import {
  listBuildings,
  createBuilding as apiCreateBuilding,
  deleteBuilding as apiDeleteBuilding,
  updateBuilding as apiUpdateBuilding,
  getBuilding,
  updateBuildingConfig,
} from '@/api/buildings';

const buildings = ref([]);
const newBuildingName = ref('');
const router = useRouter();
const infoVisible = ref(false);
const infoMessage = ref('');
const confirmVisible = ref(false);
const confirmMessage = ref('');
const confirmRow = ref(null);
const downloadConfigBeforeDelete = ref(true);
const createVisible = ref(false);
const renameVisible = ref(false);
const selectedBuildings = ref([]);
const batchConfirmVisible = ref(false);
const batchConfirmMessage = ref('');
const downloadConfigBeforeBatchDelete = ref(true);
const renameName = ref('');
const renameSort = ref(null);
const renameRow = ref(null);
const publishingId = ref(null);
const copyConfirmVisible = ref(false);
const copyConfirmMessage = ref('');
const copyRow = ref(null);
const copying = ref(false);
const importVisible = ref(false);
const importing = ref(false);
const importFileInput = ref(null);
const importFileName = ref('');
const importBuildingName = ref('');
const importConfig = ref(null);

function normalizePublished(value) {
  return value === true || value === 'true' || value === 1 || value === '1';
}

function sortDrawingBuildings(items) {
  return [...items].sort((a, b) => {
    const aSort = Number(a?.sort);
    const bSort = Number(b?.sort);
    const aHasSort = Number.isFinite(aSort);
    const bHasSort = Number.isFinite(bSort);
    if (aHasSort && bHasSort && aSort !== bSort) return aSort - bSort;
    if (aHasSort !== bHasSort) return aHasSort ? -1 : 1;
    return String(a?.name || a?.id || '').localeCompare(String(b?.name || b?.id || ''), 'zh-Hans-CN');
  });
}

async function loadBuildings() {
  try {
    const records = Array.isArray(await listBuildings())
      ? (await listBuildings()).map((item) => ({ ...item, published: normalizePublished(item?.published) }))
      : [];
    buildings.value = sortDrawingBuildings(records);
    selectedBuildings.value = [];
  } catch (error) {
    // ignore
  }
}

async function handlePublishedChange(row) {
  const published = normalizePublished(row.published);
  row.published = published;
  publishingId.value = row.id;
  try {
    await apiUpdateBuilding(row.id, {
      name: row.name,
      published,
      sort: row.sort,
    });
    await loadBuildings();
  } catch (error) {
    row.published = !published;
    infoMessage.value = '更新推送状态失败';
    infoVisible.value = true;
  } finally {
    publishingId.value = null;
  }
}

async function createBuilding() {
  const name = newBuildingName.value.trim();
  if (!name) {
    infoMessage.value = '请输入大楼名称';
    infoVisible.value = true;
    return;
  }
  try {
    const building = await apiCreateBuilding({ name });
    newBuildingName.value = '';
    createVisible.value = false;
    await loadBuildings();
    if (building?.id) {
      router.push({ path: '/editor', query: { id: building.id } });
    }
  } catch (error) {
    infoMessage.value = '新建大楼失败';
    infoVisible.value = true;
  }
}

function openCreateDialog() {
  newBuildingName.value = '';
  createVisible.value = true;
}

function openImportDialog() {
  importFileName.value = '';
  importBuildingName.value = '';
  importConfig.value = null;
  importVisible.value = true;
}

function handleImportFileChange(event) {
  const file = event?.target?.files?.[0];
  if (!file) return;
  importFileName.value = file.name;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(String(reader.result || ''));
      if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
        throw new Error('配置格式无效');
      }
      importConfig.value = parsed;
      if (!importBuildingName.value) {
        importBuildingName.value = file.name.replace(/\.json$/i, '') || '导入大楼';
      }
    } catch (error) {
      importConfig.value = null;
      infoMessage.value = 'JSON 文件格式错误，无法导入';
      infoVisible.value = true;
    }
  };
  reader.onerror = () => {
    importConfig.value = null;
    infoMessage.value = '读取 JSON 文件失败';
    infoVisible.value = true;
  };
  reader.readAsText(file);
}

async function confirmImport() {
  const name = importBuildingName.value.trim();
  if (!importConfig.value) {
    infoMessage.value = '请选择有效的 JSON 配置文件';
    infoVisible.value = true;
    return;
  }
  if (!name) {
    infoMessage.value = '请输入大楼名称';
    infoVisible.value = true;
    return;
  }
  importing.value = true;
  try {
    const building = await apiCreateBuilding({ name });
    if (!building?.id) throw new Error('创建大楼未返回 ID');
    await updateBuildingConfig(building.id, importConfig.value);
    importVisible.value = false;
    await loadBuildings();
    infoMessage.value = 'JSON 导入成功，已创建新大楼';
    infoVisible.value = true;
  } catch (error) {
    infoMessage.value = '导入 JSON 创建大楼失败';
    infoVisible.value = true;
  } finally {
    importing.value = false;
    if (importFileInput.value) importFileInput.value.value = '';
  }
}

function editBuilding(row) {
  router.push({ path: '/editor', query: { id: row.id } });
}

function viewBuilding(row) {
  router.push({ path: '/building-view', query: { id: row.id } });
}

function openRenameDialog(row) {
  renameRow.value = row;
  renameName.value = row?.name || '';
  const sort = Number(row?.sort);
  renameSort.value = Number.isFinite(sort) ? sort : null;
  renameVisible.value = true;
}

function openCopyDialog(row) {
  copyRow.value = row;
  copyConfirmMessage.value = `确认复制大楼 "${row.name}" (${row.id}) 吗？\n将创建“${row.name} - 副本”，并复制该大楼的配置。`;
  copyConfirmVisible.value = true;
}

function handleSelectionChange(selection) {
  selectedBuildings.value = selection || [];
}

function openBatchDeleteDialog() {
  const count = selectedBuildings.value.length;
  if (!count) return;
  batchConfirmMessage.value = `确认删除选中的 ${count} 个大楼吗？\n对应配置也会被删除，且无法恢复。`;
  downloadConfigBeforeBatchDelete.value = true;
  batchConfirmVisible.value = true;
}

async function deleteBuilding(row) {
  confirmRow.value = row;
  confirmMessage.value = `确认删除大楼 "${row.name}" (${row.id}) 吗？\n该大楼的配置也会被删除，且无法恢复。`;
  downloadConfigBeforeDelete.value = true;
  confirmVisible.value = true;
}

function buildConfigDownloadName(row) {
  const safeName = String(row?.name || 'building').replace(/[\\/:*?"<>|]/g, '_');
  return `${safeName}-${row?.id || 'config'}.json`;
}

async function downloadBuildingConfig(row) {
  const building = await getBuilding(row.id);
  if (!building) throw new Error('未获取到大楼配置');
  const config = typeof building.config === 'string'
    ? JSON.parse(building.config)
    : (building.config || {});
  const blob = new Blob([JSON.stringify(config, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = buildConfigDownloadName(building);
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

async function confirmDelete() {
  const row = confirmRow.value;
  if (!row) return;
  try {
    if (downloadConfigBeforeDelete.value) {
      await downloadBuildingConfig(row);
    }
    await apiDeleteBuilding(row.id);
    await loadBuildings();
  } catch (error) {
    infoMessage.value = '删除失败';
    infoVisible.value = true;
  } finally {
    confirmVisible.value = false;
    confirmRow.value = null;
  }
}

async function confirmBatchDelete() {
  const targets = [...selectedBuildings.value];
  if (!targets.length) return;
  let failed = 0;
  for (const row of targets) {
    try {
      if (downloadConfigBeforeBatchDelete.value) {
        await downloadBuildingConfig(row);
      }
      await apiDeleteBuilding(row.id);
    } catch (error) {
      failed += 1;
    }
  }
  batchConfirmVisible.value = false;
  await loadBuildings();
  if (failed > 0) {
    infoMessage.value = `批量删除完成，有 ${failed} 条失败。`;
    infoVisible.value = true;
  }
}

async function confirmCopy() {
  const row = copyRow.value;
  if (!row || copying.value) return;

  copying.value = true;
  try {
    const sourceBuilding = await getBuilding(row.id);
    const building = await apiCreateBuilding({
      name: `${row.name} - 副本`,
      published: normalizePublished(sourceBuilding?.published ?? row.published),
      sort: sourceBuilding?.sort ?? row.sort,
    });
    if (!building?.id) throw new Error('复制大楼未返回 ID');
    if (sourceBuilding?.config) {
      await updateBuildingConfig(building.id, sourceBuilding.config);
    }

    copyConfirmVisible.value = false;
    copyRow.value = null;
    await loadBuildings();
    infoMessage.value = '大楼复制成功';
    infoVisible.value = true;
  } catch (error) {
    infoMessage.value = '复制大楼失败';
    infoVisible.value = true;
  } finally {
    copying.value = false;
  }
}

async function confirmRename() {
  const row = renameRow.value;
  if (!row) return;
  const name = renameName.value.trim();
  if (!name) {
    infoMessage.value = '请输入新的大楼名称';
    infoVisible.value = true;
    return;
  }
  try {
    await apiUpdateBuilding(row.id, {
      name,
      published: normalizePublished(row.published),
      sort: renameSort.value,
    });
    await loadBuildings();
    renameVisible.value = false;
    renameRow.value = null;
  } catch (error) {
    infoMessage.value = '重命名失败';
    infoVisible.value = true;
  }
}

onMounted(() => {
  loadBuildings();
});
</script>
