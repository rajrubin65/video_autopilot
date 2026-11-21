import {
  Trend, TrendAnalysis, Script, ScriptScene,
  VideoProject, Channel, ProviderHealth, ModelInfo, PromptProfile,
  AutomationSchedule, AutomationRule
} from '../types';

const API_BASE = '/api/v1';

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const errorBody = await res.text();
    throw new Error(`API Error ${res.status}: ${errorBody}`);
  }
  return res.json();
}

export const api = {
  // Trends
  getTrends: (params?: { category?: string; platform?: string; format?: string; region?: string; date_preset?: string; sort_by?: string; search?: string }) => {
    const query = new URLSearchParams(params as any).toString();
    return fetchJSON<Trend[]>(`/trends${query ? `?${query}` : ''}`);
  },
  getTrendById: (id: string) => fetchJSON<Trend>(`/trends/${id}`),
  syncLiveTrends: (options?: { query?: string; region?: string; format?: string; category?: string; limit?: number } | string, limit?: number) => {
    const params = new URLSearchParams();
    if (typeof options === 'string') {
      if (options) params.append('query', options);
      if (limit) params.append('limit', limit.toString());
    } else if (options) {
      if (options.query) params.append('query', options.query);
      if (options.region && options.region !== 'All') params.append('region', options.region);
      if (options.format && options.format !== 'All') params.append('format', options.format);
      if (options.category && options.category !== 'All') params.append('category', options.category);
      if (options.limit) params.append('limit', options.limit.toString());
    }
    return fetchJSON<Trend[]>(`/trends/sync-live?${params.toString()}`, { method: 'POST' });
  },
  analyzeTrend: (id: string) => fetchJSON<TrendAnalysis>(`/trends/${id}/analyze`, { method: 'POST' }),
  importTrendUrl: (data: { url: string; platform?: string; category?: string; region?: string }) =>
    fetchJSON<Trend>(`/trends/import-url`, { method: 'POST', body: JSON.stringify(data) }),

  // Scripts
  getScripts: (channelId?: string, status?: string) => {
    const params = new URLSearchParams();
    if (channelId) params.append('channel_id', channelId);
    if (status) params.append('status', status);
    return fetchJSON<Script[]>(`/scripts?${params.toString()}`);
  },
  getScriptById: (id: string) => fetchJSON<Script>(`/scripts/${id}`),
  generateScript: (payload: any) => fetchJSON<Script>(`/scripts/generate`, { method: 'POST', body: JSON.stringify(payload) }),
  updateScript: (id: string, payload: any) => fetchJSON<Script>(`/scripts/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  approveScript: (id: string) => fetchJSON<Script>(`/scripts/${id}/approve`, { method: 'POST' }),

  // Video Lab
  getVideoProjects: (channelId?: string) => {
    const query = channelId ? `?channel_id=${channelId}` : '';
    return fetchJSON<VideoProject[]>(`/video-lab/projects${query}`);
  },
  getVideoProjectById: (id: string) => fetchJSON<VideoProject>(`/video-lab/projects/${id}`),
  createVideoProject: (payload: any) => fetchJSON<VideoProject>(`/video-lab/projects`, { method: 'POST', body: JSON.stringify(payload) }),
  createProjectFromScript: (scriptId: string) => fetchJSON<VideoProject>(`/video-lab/projects/from-script/${scriptId}`, { method: 'POST' }),
  refinePrompt: (payload: any) => fetchJSON<any>(`/video-lab/refine-prompt`, { method: 'POST', body: JSON.stringify(payload) }),
  generateScene: (sceneId: string) => fetchJSON<any>(`/video-lab/scenes/${sceneId}/generate`, { method: 'POST' }),
  renderProject: (projectId: string) => fetchJSON<VideoProject>(`/video-lab/projects/${projectId}/render`, { method: 'POST' }),

  // Channels
  getChannels: () => fetchJSON<Channel[]>(`/channels`),
  createChannel: (payload: any) => fetchJSON<Channel>(`/channels`, { method: 'POST', body: JSON.stringify(payload) }),

  // Providers & Dynamic Models
  getProvidersHealth: () => fetchJSON<Record<string, ProviderHealth>>(`/providers/health`),
  getActiveProvider: () => fetchJSON<{ active_llm_provider: string; active_models: Record<string, string>; available_providers: string[] }>(`/providers/active`),
  setActiveProvider: (provider_key: string) => fetchJSON<any>(`/providers/set-active`, { method: 'POST', body: JSON.stringify({ provider_key }) }),
  setActiveModel: (provider_key: string, model_id: string) => fetchJSON<any>(`/providers/set-active-model`, { method: 'POST', body: JSON.stringify({ provider_key, model_id }) }),
  getProviderModels: (providerKey?: string) => fetchJSON<any>(providerKey ? `/providers/${providerKey}/models` : `/providers/models`),
  configureProvider: (provider_key: string, api_key: string) => fetchJSON<any>(`/providers/configure`, { method: 'POST', body: JSON.stringify({ provider_key, api_key }) }),
  testProviderConnectivity: (key: string) => fetchJSON<any>(`/providers/test-connectivity/${key}`, { method: 'POST' }),

  // Prompts
  getPrompts: (category?: string) => fetchJSON<PromptProfile[]>(`/prompts${category ? `?category=${category}` : ''}`),

  // Scheduler & Rules
  getSchedules: () => fetchJSON<AutomationSchedule[]>(`/scheduler/schedules`),
  getRules: () => fetchJSON<AutomationRule[]>(`/scheduler/rules`),
  getNotifications: () => fetchJSON<any[]>(`/scheduler/notifications`),

  // Analytics & Publishing
  getAnalyticsOverview: () => fetchJSON<any>(`/analytics/overview`),
  getPublishingJobs: () => fetchJSON<any[]>(`/publishing/jobs`),
  requestPublishing: (projectId: string) => fetchJSON<any>(`/publishing/request-approval/${projectId}`, { method: 'POST' }),

  // Characters & Assets
  getCharacters: () => fetchJSON<any[]>(`/assets/characters`),
  getVoices: () => fetchJSON<any[]>(`/assets/voices`),

  // Content Ideas
  getIdeas: () => fetchJSON<any[]>(`/ideas`),
  generateIdeasFromTrends: () => fetchJSON<any[]>(`/ideas/generate-from-trends`, { method: 'POST' }),
};
