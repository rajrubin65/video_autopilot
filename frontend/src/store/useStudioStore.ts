import { create } from 'zustand';
import { Channel, Trend, Script, VideoProject } from '../types';

interface StudioState {
  currentChannel: Channel | null;
  channels: Channel[];
  selectedTrend: Trend | null;
  selectedScript: Script | null;
  selectedProject: VideoProject | null;
  sidebarExpanded: boolean;
  searchQuery: string;
  unreadNotifications: number;
  
  setCurrentChannel: (channel: Channel) => void;
  setChannels: (channels: Channel[]) => void;
  setSelectedTrend: (trend: Trend | null) => void;
  setSelectedScript: (script: Script | null) => void;
  setSelectedProject: (project: VideoProject | null) => void;
  toggleSidebar: () => void;
  setSearchQuery: (query: string) => void;
  setUnreadNotifications: (count: number) => void;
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

  setCurrentChannel: (channel) => set({ currentChannel: channel }),
  setChannels: (channels) => set({ channels }),
  setSelectedTrend: (trend) => set({ selectedTrend: trend }),
  setSelectedScript: (script) => set({ selectedScript: script }),
  setSelectedProject: (project) => set({ selectedProject: project }),
  toggleSidebar: () => set((state) => ({ sidebarExpanded: !state.sidebarExpanded })),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  setUnreadNotifications: (count) => set({ unreadNotifications: count }),
}));
