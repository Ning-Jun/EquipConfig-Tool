<template>
  <div class="drawing-nav-tabs flex gap-1 border-b border-slate-200 mb-6">
    <button
      v-for="tab in tabs"
      :key="tab.name"
      class="px-4 py-2 text-sm font-medium transition-colors rounded-t"
      :class="
        currentRoute === tab.name
          ? 'text-primary border-b-2 border-primary -mb-px bg-white'
          : 'text-slate-500 hover:text-slate-700'
      "
      @click="router.push({ name: tab.name })"
    >
      {{ tab.label }}
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const currentRoute = computed(() => route.name);

const tabs = [
  { name: 'buildings', label: '大楼列表' },
  { name: 'templates', label: '模板配置' },
  { name: 'floor-groups', label: '楼层分组' },
  { name: 'base-config', label: '基础配置' },
  { name: 'guide', label: '使用说明' },
];
</script>
