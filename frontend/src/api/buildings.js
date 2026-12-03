import request from './request';

export const listBuildings = (params) => request.get('/api/buildings', { params });

export const createBuilding = (data) => request.post('/api/buildings', data);

export const getBuilding = (id) => request.get(`/api/buildings/${id}`);

export const updateBuilding = (id, data) => request.put(`/api/buildings/${id}`, data);

export const deleteBuilding = (id) => request.delete(`/api/buildings/${id}`);

export const updateBuildingConfig = (id, config) =>
  request.put(`/api/buildings/${id}/config`, { config });
