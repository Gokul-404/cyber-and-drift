import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// API endpoints
export const apiService = {
  // Health
  health: () => api.get('/health'),
  
  // CTIRA Integration
  ctira: {
    health: () => api.get('/api/v1/ctira/health'),
    analyze: (threat) => api.post('/api/v1/ctira/analyze', { threat_description: threat }),
    metrics: () => api.get('/api/v1/ctira/metrics'),
    drift: () => api.get('/api/v1/ctira/drift'),
    predictions: (limit = 100) => api.get(`/api/v1/ctira/predictions?limit=${limit}`),
  },
  
  // Drift Detection
  drift: {
    status: () => api.get('/api/v1/drift/status'),
    history: (modelName, limit = 50) => api.get(`/api/v1/drift/models/${modelName}/history?limit=${limit}`),
    latest: (modelName) => api.get(`/api/v1/drift/models/${modelName}/latest`),
    check: (modelName, refFile, currFile) => {
      const formData = new FormData();
      formData.append('reference_file', refFile);
      formData.append('current_file', currFile);
      return api.post(`/api/v1/drift/check?model_name=${encodeURIComponent(modelName)}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
    },
  },
  
  // Model Management
  models: {
    getAll: (userId = 'default') => api.get(`/api/v1/models/?user_id=${userId}`),
    getById: (modelId) => api.get(`/api/v1/models/${modelId}`),
    upload: (formData) => api.post('/api/v1/models/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
    train: (formData) => api.post('/api/v1/models/train', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
    checkDrift: (modelId) => api.post(`/api/v1/models/${modelId}/check-drift`),
    getTrainingJobs: (userId = 'default') => api.get(`/api/v1/models/training/jobs?user_id=${userId}`),
    getTrainingJob: (jobId) => api.get(`/api/v1/models/training/jobs/${jobId}`),
    batchCheckDrift: (modelIds, userId = 'default') => api.post('/api/v1/models/batch-check-drift', {
      model_ids: modelIds,
      user_id: userId
    }),
    getStatusSummary: (userId = 'default') => api.get(`/api/v1/models/status/summary?user_id=${userId}`),
  },
  
  // Threat Detection
  threats: {
    getAll: (severity, limit = 50) => api.get(`/api/v1/threats/?severity=${severity}&limit=${limit}`),
    analyze: (event, useCtira = true) => api.post('/api/v1/threats/analyze', { event, use_ctira: useCtira }),
    statistics: () => api.get('/api/v1/threats/statistics'),
    getById: (threatId) => api.get(`/api/v1/threats/${threatId}`),
    batchAnalyze: (events, useCtira = true) => api.post('/api/v1/threats/batch-analyze', { events, use_ctira: useCtira }),
    scanWebsite: (url, useApis = false) => api.post('/api/v1/threats/scan-website', { url, use_apis: useApis }),
    scanHistory: (limit = 20) => api.get(`/api/v1/threats/scan-history?limit=${limit}`),
    scanCloud: (platform, simulate = true) => api.post('/api/v1/threats/scan-cloud', { platform, simulate }),
  },
  
  // Threat Prevention
  prevention: {
    respond: (threatId, threatData, manualOverride = false) => api.post('/api/v1/prevention/respond', {
      threat_id: threatId,
      threat_data: threatData,
      manual_override: manualOverride
    }),
    history: (limit = 50) => api.get(`/api/v1/prevention/history?limit=${limit}`),
    status: () => api.get('/api/v1/prevention/status'),
    configure: (autoResponseEnabled, severityThreshold) => api.post('/api/v1/prevention/configure', {
      auto_response_enabled: autoResponseEnabled,
      severity_threshold: severityThreshold
    }),
    getActions: () => api.get('/api/v1/prevention/actions'),
  },
  
  // Ping
  ping: () => api.get('/api/v1/ping'),
};

export default api;