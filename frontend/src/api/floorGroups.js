import request from './request';

export const listFloorGroups = (params) => request.get('/api/floor-groups', { params });

export const createFloorGroup = (data) => request.post('/api/floor-groups', data);

export const updateFloorGroup = (id, data) => request.put(`/api/floor-groups/${id}`, data);

export const deleteFloorGroup = (id) => request.delete(`/api/floor-groups/${id}`);
