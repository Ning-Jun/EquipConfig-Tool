<template>
  <div class="max-w-6xl mx-auto px-6 py-6 space-y-4">
    <DrawingNavTabs />
    <div class="flex items-center justify-between">
      <h2 class="text-lg font-bold text-slate-800">楼层分组</h2>
      <div class="flex items-center gap-2">
        <el-button type="primary" size="small" @click="openCreateDialog">新增分组</el-button>
        <el-button
          type="danger"
          size="small"
          :disabled="!selectedRows.length"
          @click="openBatchDeleteDialog"
        >
          批量删除
        </el-button>
      </div>
    </div>

    <el-table :data="groups" stripe class="w-full" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="48" />
      <el-table-column prop="name" label="分组名" min-width="220" />
      <el-table-column prop="id" label="ID" min-width="220" />
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button type="primary" link size="small" @click="openEditDialog(scope.row)">重命名</el-button>
          <el-button type="danger" link size="small" @click="confirmDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

  </div>

  <el-dialog v-model="createVisible" title="新增分组" width="420px">
      <el-form label-position="top">
        <el-form-item label="分组名称">
          <el-input v-model="formName" placeholder="请输入分组名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="createGroup">保存</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="editVisible" title="重命名分组" width="420px">
      <el-form label-position="top">
        <el-form-item label="分组名称">
          <el-input v-model="formName" placeholder="请输入分组名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="deleteVisible" title="确认删除" width="420px">
      <div class="text-sm text-slate-700 whitespace-pre-line">{{ deleteMessage }}</div>
      <template #footer>
        <el-button @click="deleteVisible = false">取消</el-button>
        <el-button type="danger" @click="doDelete">删除</el-button>
      </template>
  </el-dialog>

  <el-dialog v-model="batchDeleteVisible" title="确认批量删除" width="420px">
      <div class="text-sm text-slate-700 whitespace-pre-line">{{ batchDeleteMessage }}</div>
      <template #footer>
        <el-button @click="batchDeleteVisible = false">取消</el-button>
        <el-button type="danger" @click="doBatchDelete">删除</el-button>
      </template>
  </el-dialog>
</template>

<script setup>
import '@/styles/drawing.css';
import { onMounted, ref } from 'vue';
import DrawingNavTabs from './DrawingNavTabs.vue';
import {
  listFloorGroups,
  createFloorGroup,
  updateFloorGroup,
  deleteFloorGroup
} from '@/api/floorGroups';

const groups = ref([]);
const selectedRows = ref([]);

const createVisible = ref(false);
const editVisible = ref(false);
const deleteVisible = ref(false);
const batchDeleteVisible = ref(false);

const formName = ref('');
const editingId = ref('');
const deleteId = ref('');
const deleteMessage = ref('');
const batchDeleteMessage = ref('');

function resetForm() {
  formName.value = '';
  editingId.value = '';
}

async function loadGroups() {
  try {
    const rows = await listFloorGroups();
    groups.value = Array.isArray(rows) ? rows : [];
  } catch (e) {
    // ignore
  }
}

function openCreateDialog() {
  resetForm();
  createVisible.value = true;
}

async function createGroup() {
  const name = formName.value.trim();
  if (!name) return;
  await createFloorGroup({ name });
  createVisible.value = false;
  await loadGroups();
}

function openEditDialog(row) {
  editingId.value = row.id;
  formName.value = row.name;
  editVisible.value = true;
}

async function saveEdit() {
  const name = formName.value.trim();
  if (!name || !editingId.value) return;
  await updateFloorGroup(editingId.value, { name });
  editVisible.value = false;
  await loadGroups();
}

function confirmDelete(row) {
  deleteId.value = row.id;
  deleteMessage.value = `确认删除分组 "${row.name}" (${row.id}) 吗？`;
  deleteVisible.value = true;
}

async function doDelete() {
  if (!deleteId.value) return;
  await deleteFloorGroup(deleteId.value);
  deleteVisible.value = false;
  await loadGroups();
}

function handleSelectionChange(selection) {
  selectedRows.value = selection || [];
}

function openBatchDeleteDialog() {
  if (!selectedRows.value.length) return;
  batchDeleteMessage.value = `确认删除选中的 ${selectedRows.value.length} 个分组吗？`;
  batchDeleteVisible.value = true;
}

async function doBatchDelete() {
  for (const row of selectedRows.value) {
    try {
      await deleteFloorGroup(row.id);
    } catch (e) {
      // ignore single failure
    }
  }
  batchDeleteVisible.value = false;
  await loadGroups();
}

onMounted(() => {
  loadGroups();
});
</script>
