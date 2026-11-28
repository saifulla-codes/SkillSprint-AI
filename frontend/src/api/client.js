const API_BASE = '/api/v1';

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('skillsprint_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const errorMsg = data.error || data.message || `Request failed with status ${response.status}`;
    const error = new Error(errorMsg);
    error.status = response.status;
    error.data = data;
    throw error;
  }

  return data;
}

export const api = {
  // Auth
  register: (payload) => apiRequest('/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) => apiRequest('/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  getMe: () => apiRequest('/auth/me'),

  // Onboarding
  quickStart: (payload) => apiRequest('/onboarding/quick-start', { method: 'POST', body: JSON.stringify(payload) }),
  guidedStart: (payload) => apiRequest('/onboarding/guided-start', { method: 'POST', body: JSON.stringify(payload) }),

  // Experiment
  getVariant: () => apiRequest('/experiment/variant'),
  logExposure: (payload) => apiRequest('/experiment/exposure', { method: 'POST', body: JSON.stringify(payload) }),
  getAnalytics: (cohort = 'live') => apiRequest(`/experiment/analytics?cohort=${cohort}`),
  getFlagsmithStatus: () => apiRequest('/experiment/flagsmith-status'),

  // Dashboard & Roadmaps
  getDashboard: () => apiRequest('/dashboard/summary'),
  getRoadmap: () => apiRequest('/roadmaps/current'),
  switchTrack: (payload) => apiRequest('/roadmaps/switch-track', { method: 'POST', body: JSON.stringify(payload) }),

  // Tasks
  getTodayTasks: () => apiRequest('/tasks/today'),
  getTask: (id) => apiRequest(`/tasks/${id}`),
  startTask: (id) => apiRequest(`/tasks/${id}/start`, { method: 'POST' }),
  validateTask: (id, payload) => apiRequest(`/tasks/${id}/validate`, { method: 'POST', body: JSON.stringify(payload) }),
  completeTask: (id, payload) => apiRequest(`/tasks/${id}/complete`, { method: 'POST', body: JSON.stringify(payload) }),

  // AI Assistant
  explainConcept: (payload) => apiRequest('/ai/explain', { method: 'POST', body: JSON.stringify(payload) }),
  getTaskHint: (payload) => apiRequest('/ai/hint', { method: 'POST', body: JSON.stringify(payload) }),
  getSkillGapAnalysis: () => apiRequest('/ai/skill-gap'),

  // Profile
  getProfile: () => apiRequest('/profile'),
  updateProfile: (payload) => apiRequest('/profile', { method: 'PUT', body: JSON.stringify(payload) }),
};
