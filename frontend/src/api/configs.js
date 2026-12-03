import request from './request';

export const uploadConfigJson = (formData) =>
  request.post('/api/configs/json', formData);

export const getConfig = (id) => request.get(`/api/configs/${id}`);
