import { create } from 'zustand';
import { Channel, Trend, Script, VideoProject } from '../types';
import { api } from '../services/api';

export interface ScriptFormDraft {
  topic: string;
  targetPlatform: string;
  videoFormat: string;
  targetDuration: string;
  language: string;
  tone: string;
  customInstructions: string;
}

interface StudioState {
  currentChannel: Channel | null;
  channels: Channel[];
  selectedTrend: Trend | null;
  selectedScript: Script | null;
  selectedProject: VideoProject | null;
  sidebarExpanded: boolean;
  searchQuery: string;
  unreadNotifications: number;

  // Persistent Script Generation State across route switches
  scriptGenerating: boolean;
  scriptGeneratingTopic: string;
  scriptError: string | null;
  scriptFormDraft: ScriptFormDraft;
  
  setCurrentChannel: (channel: Channel) => void;
  setChannels: (channels: Channel[]) => void;
  setSelectedTrend: (trend: Trend | null) => void;
  setSelectedScript: (script: Script | null) => void;
  setSelectedProject: (project: VideoProject | null) => void;
  toggleSidebar: () => void;
  setSearchQuery: (query: string) => void;
  setUnreadNotifications: (count: number) => void;
  setScriptFormDraft: (patch: Partial<ScriptFormDraft>) => void;
  startScriptGeneration: (payload: any) => Promise<Script | null>;
}

export const useStudioStore = create<StudioState>((set) => ({
  currentChannel: null,
  channels: [],
  selectedTrend: null,
  selectedScript: null,
  selectedProject: null,
  sidebarExpanded: true,
  searchQuery: '',
  unreadNotifications: 2,

  scriptGenerating: false,
  scriptGeneratingTopic: '',
  scriptError: null,
  scriptFormDraft: {
    topic: '',
    targetPlatform: 'YouTube',
    videoFormat: 'Long-form',
    targetDuration: '10 min',
    language: 'en',
    tone: 'Cinematic & Authoritative',
    customInstructions: '',
  },

  setCurrentChannel: (channel) => set({ currentChannel: channel }),
  setChannels: (channels) => set({ channels }),
  setSelectedTrend: (trend) => set({ selectedTrend: trend }),
  setSelectedScript: (script) => set({ selectedScript: script }),
  setSelectedProject: (project) => set({ selectedProject: project }),
  toggleSidebar: () => set((state) => ({ sidebarExpanded: !state.sidebarExpanded })),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  setUnreadNotifications: (count) => set({ unreadNotifications: count }),
  setScriptFormDraft: (patch) =>
    set((state) => ({ scriptFormDraft: { ...state.scriptFormDraft, ...patch } })),
  startScriptGeneration: async (payload) => {
    set({
      scriptGenerating: true,
      scriptGeneratingTopic: payload?.topic || 'Video Script',
      scriptError: null,
    });
    try {
      const newScript = await api.generateScript(payload);
      set({ selectedScript: newScript, scriptGenerating: false, scriptGeneratingTopic: '' });
      return newScript;
    } catch (err: any) {
      set({
        scriptGenerating: false,
        scriptGeneratingTopic: '',
        scriptError: err?.message || 'Script generation failed',
      });
      return null;
    }
  },
}));
