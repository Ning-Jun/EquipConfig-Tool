import { createRouter, createWebHashHistory } from 'vue-router';

const routes = [
  { path: '/', redirect: '/buildings' },
  {
    path: '/buildings',
    name: 'buildings',
    component: () => import('@/views/BuildingList.vue'),
  },
  {
    path: '/base-config',
    name: 'base-config',
    component: () => import('@/views/BuildingBaseConfig.vue'),
  },
  {
    path: '/templates',
    name: 'templates',
    component: () => import('@/views/TemplateConfig.vue'),
  },
  {
    path: '/floor-groups',
    name: 'floor-groups',
    component: () => import('@/views/FloorGroup.vue'),
  },
  {
    path: '/editor',
    name: 'editor',
    component: () => import('@/views/EditorView.vue'),
  },
  {
    path: '/building-view',
    name: 'building-view',
    component: () => import('@/views/BuildingViewerView.vue'),
  },
  {
    path: '/floor-detail',
    name: 'floor-detail',
    component: () => import('@/views/FloorDetailView.vue'),
  },
  {
    path: '/guide',
    name: 'guide',
    component: () => import('@/views/GuideView.vue'),
  },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;
