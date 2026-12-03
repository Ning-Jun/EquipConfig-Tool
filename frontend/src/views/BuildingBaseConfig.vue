<template>
  <div class="max-w-6xl mx-auto px-6 py-6 space-y-6">
    <DrawingNavTabs />
    <div class="flex items-center justify-between">
      <div>
        <h2 class="text-lg font-bold text-slate-800">大楼基础配置</h2>
        <p class="text-xs text-slate-500 mt-1">
          作为新建大楼/楼层的默认值，可在具体大楼内再次调整。
        </p>
      </div>
      <div class="flex gap-2">
        <el-button @click="resetConfig">重置为默认</el-button>
        <el-button type="primary" @click="saveConfig">保存配置</el-button>
      </div>
    </div>

    <el-card shadow="never" class="border border-slate-200">
      <template #header>
        <div class="flex items-center justify-between">
          <span class="font-semibold text-slate-700">分组定义</span>
          <el-button type="primary" link size="small" @click="addGroup">新增分组</el-button>
        </div>
      </template>
      <div class="space-y-3">
        <div
          v-for="(group, index) in form.groups"
          :key="group.key || index"
          class="flex items-center gap-3"
        >
          <el-input v-model="group.key" size="small" class="w-40" placeholder="Key" />
          <el-input v-model="group.name" size="small" class="w-52" placeholder="名称" />
          <el-color-picker v-model="group.color" size="small" />
          <el-button
            v-if="form.groups.length > 1"
            size="small"
            type="danger"
            link
            @click="removeGroup(index)"
          >
            删除
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="border border-slate-200">
      <template #header>
        <div class="flex items-center justify-between">
          <span class="font-semibold text-slate-700">状态定义</span>
          <el-button type="primary" link size="small" @click="addStatus">新增状态</el-button>
        </div>
      </template>
      <div class="space-y-3">
        <div
          v-for="(status, index) in form.statuses"
          :key="status.key || index"
          class="flex items-center gap-3"
        >
          <el-input v-model="status.key" size="small" class="w-40 font-mono" placeholder="Key" />
          <el-input v-model="status.name" size="small" class="w-52" placeholder="名称" />
          <el-color-picker v-model="status.color" size="small" />
          <el-button
            v-if="form.statuses.length > 1"
            size="small"
            type="danger"
            link
            @click="removeStatus(index)"
          >
            删除
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="border border-slate-200">
      <template #header>
        <div class="flex items-center justify-between">
          <span class="font-semibold text-slate-700">规模与视图默认值</span>
        </div>
      </template>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <el-form label-position="top">
          <el-form-item label="默认楼层数">
            <el-input-number v-model="form.floorCount" :min="0" :max="200" />
          </el-form-item>
          <el-form-item label="层间距 (m)">
            <el-input-number v-model="form.floorGap" :min="1" :step="0.5" />
          </el-form-item>
          <el-form-item label="楼板厚度 (m)">
            <el-input-number v-model="form.floorThickness" :min="0.1" :step="0.1" />
          </el-form-item>
        </el-form>
        <el-form label-position="top">
          <el-form-item label="房间透明度">
            <el-slider v-model="form.roomOpacity" :min="0.1" :max="1" :step="0.05" show-input />
          </el-form-item>
          <el-form-item label="初始视图缩放">
            <el-input-number v-model="form.viewScale" :min="0.2" :max="3" :step="0.1" />
          </el-form-item>
        </el-form>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import '@/styles/drawing.css';
import { reactive } from 'vue';
import DrawingNavTabs from './DrawingNavTabs.vue';
import { ElMessage } from 'element-plus';
import { v4 as uuidv4 } from 'uuid';
import { loadBaseConfig, saveBaseConfig, resetBaseConfig, defaultBaseConfig } from '@/stores/baseConfig';

const form = reactive(loadBaseConfig());

function addGroup() {
  form.groups.push({
    key: `group-${uuidv4()}`,
    name: '新分组',
    color: '#38bdf8'
  });
}

function removeGroup(index) {
  if (form.groups.length <= 1) return;
  form.groups.splice(index, 1);
}

function addStatus() {
  form.statuses.push({
    key: `status-${uuidv4()}`,
    name: '新状态',
    color: '#94a3b8'
  });
}

function removeStatus(index) {
  if (form.statuses.length <= 1) return;
  form.statuses.splice(index, 1);
}

function normalizeList(list, fallback) {
  const valid = (list || []).filter((item) => item.key && item.name);
  return valid.length ? valid : fallback;
}

function saveConfig() {
  const payload = {
    ...form,
    statuses: normalizeList(form.statuses, defaultBaseConfig.statuses),
    groups: normalizeList(form.groups, defaultBaseConfig.groups)
  };
  const saved = saveBaseConfig(payload);
  Object.assign(form, saved);
  ElMessage.success('已保存基础配置');
}

function resetConfig() {
  const reset = resetBaseConfig();
  Object.assign(form, reset);
  ElMessage.success('已重置为默认配置');
}
</script>
