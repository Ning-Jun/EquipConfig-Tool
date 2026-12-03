<template>
  <!-- 整楼查看场景：仅看楼体结构，不展示每个空间名称。 -->
  <FloorConfigurator
    :allowImport="false"
    :startEmpty="true"
    :buildingId="buildingId"
    :viewerOnly="true"
    :forceHideRoomNameLabels="true"
  />
</template>

<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import FloorConfigurator from '@/components/drawing/FloorConfigurator.vue';

const route = useRoute();
const buildingId = computed(() => route.query.id || '');
</script>
