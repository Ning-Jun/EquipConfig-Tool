<template>
  <div class="h-full relative">
    <FloorConfigurator
      :allowImport="false"
      :startEmpty="true"
      :buildingId="buildingId"
      :viewerOnly="true"
      :enableTagEdit="false"
      :showReadonlyTags="true"
      :initialFloorLevel="floorLevel"
      :useExternalRoomNameLabels="true"
      :externalRoomNameLabelsVisible="showRoomNameLabels"
    />

    <div class="panel absolute right-6 top-6 px-4 py-3 rounded-xl border border-slate-100 shadow-2xl z-10 space-y-2">
      <el-checkbox v-model="showRoomNameLabels">显示已配置空间名称</el-checkbox>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, watch } from 'vue';
import { useRoute } from 'vue-router';
import FloorConfigurator from '@/components/drawing/FloorConfigurator.vue';

const route = useRoute();

const buildingDetailBaseModule = reactive({
  buildingId: '',
  floorLevel: 0
});

const displaySwitchModule = reactive({
  showRoomNameLabels: true
});

const buildingId = computed(() => buildingDetailBaseModule.buildingId);
const floorLevel = computed(() => buildingDetailBaseModule.floorLevel);
const showRoomNameLabels = computed({
  get: () => displaySwitchModule.showRoomNameLabels,
  set: (value) => {
    displaySwitchModule.showRoomNameLabels = Boolean(value);
  }
});

function getFirstAreaData() {
  buildingDetailBaseModule.buildingId = String(route.query.id || '');
}

function getSecondAreaData() {
  const level = Number(route.query.level);
  buildingDetailBaseModule.floorLevel = Number.isFinite(level) ? level : 0;
}

watch(
  () => [route.query.id, route.query.level],
  () => {
    getFirstAreaData();
    getSecondAreaData();
  },
  { immediate: true }
);
</script>
