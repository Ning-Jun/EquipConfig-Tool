import request from './request';

export const listTemplates = (params) => request.get('/api/templates', { params });

export const uploadTemplate = (formData) =>
  request.post('/api/templates/svg', formData);

export const uploadTemplatesBatch = (formData) =>
  request.post('/api/templates/svg/batch', formData);

export const updateTemplate = (id, data) => request.put(`/api/templates/${id}`, data);

export const deleteTemplate = (id) => request.delete(`/api/templates/${id}`);

export const batchAssignTemplateGroup = (data) =>
  request.put('/api/templates/batch/group', data);

export const getTemplateUsages = (id) => request.get(`/api/templates/${id}/usages`);

export const replaceTemplate = (id, formData) =>
  request.post(`/api/templates/${id}/replace`, formData);

export const uploadTemplateLabeledDiagram = (id, formData) =>
  request.post(`/api/templates/${id}/labeled-diagram`, formData);
