<template>
  <!-- 整楼编辑场景：默认不在全楼显示空间名称；选中某层后可按右侧开关显示该层空间名。 -->
  <FloorConfigurator
    :allowImport="true"
    :startEmpty="true"
    :buildingId="buildingId"
    :forceHideRoomNameLabels="true"
    :enableTagHighlight="true"
    :defaultFloorViewLocked="true"
    backRoute="/buildings"
  />
</template>

<script setup>
import { computed, reactive, watch } from 'vue';
import { useRoute } from 'vue-router';
import FloorConfigurator from '@/components/drawing/FloorConfigurator.vue';

const route = useRoute();

const buildingEditorBaseModule = reactive({
  buildingId: ''
});

const buildingId = computed(() => buildingEditorBaseModule.buildingId);

function getFirstAreaData() {
  buildingEditorBaseModule.buildingId = String(route.query.id || '');
}

watch(
  () => route.query.id,
  () => {
    getFirstAreaData();
  },
  { immediate: true }
);
</script>
