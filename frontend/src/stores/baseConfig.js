const STORAGE_KEY = 'floorplan:base-config';

export const defaultBaseConfig = {
  statuses: [
    { key: 'normal', name: '正常', color: '#94a3b8' },
    { key: 'running', name: '运行中', color: '#10b981' },
    { key: 'alert', name: '告警', color: '#ef4444' }
  ],
  groups: [
    { key: 'group-a', name: '分组 A', color: '#a78bfa' },
    { key: 'group-b', name: '分组 B', color: '#38bdf8' }
  ],
  floorCount: 5,
  floorGap: 8,
  floorThickness: 3.5,
  roomOpacity: 1,
  viewScale: 1
};

function normalizeArray(list, fallback) {
  if (!Array.isArray(list) || !list.length) return fallback;
  return list
    .map((item, idx) => ({
      key: String(item.key || item.id || `item-${idx + 1}`),
      name: item.name || item.label || `项 ${idx + 1}`,
      color: item.color || '#94a3b8'
    }))
    .filter((item) => item.key);
}

function normalizeNumber(val, fallback) {
  const num = Number(val);
  return Number.isFinite(num) ? num : fallback;
}

export function loadBaseConfig() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    return {
      statuses: normalizeArray(parsed.statuses, defaultBaseConfig.statuses),
      groups: normalizeArray(parsed.groups, defaultBaseConfig.groups),
      floorCount: normalizeNumber(parsed.floorCount, defaultBaseConfig.floorCount),
      floorGap: normalizeNumber(parsed.floorGap, defaultBaseConfig.floorGap),
      floorThickness: normalizeNumber(parsed.floorThickness, defaultBaseConfig.floorThickness),
      roomOpacity: normalizeNumber(parsed.roomOpacity, defaultBaseConfig.roomOpacity),
      viewScale: normalizeNumber(parsed.viewScale, defaultBaseConfig.viewScale)
    };
  } catch (e) {
    return { ...defaultBaseConfig };
  }
}

export function saveBaseConfig(config) {
  const merged = {
    ...defaultBaseConfig,
    ...(config || {})
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
  return loadBaseConfig();
}

export function resetBaseConfig() {
  localStorage.removeItem(STORAGE_KEY);
  return { ...defaultBaseConfig };
}
