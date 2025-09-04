/**
 * Advanced State Management Store
 * Centralized state management with Zustand for optimal performance
 */

import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';
import { immer } from 'zustand/middleware/immer';
import { subscribeWithSelector } from 'zustand/middleware';

// Types
export interface User {
  id: string;
  email: string;
  fullName: string;
  isActive: boolean;
  createdAt: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  status: 'active' | 'completed' | 'archived';
  createdAt: string;
  updatedAt: string;
}

export interface Preview {
  id: string;
  projectId: string;
  name: string;
  type: 'hero-focused' | 'feature-grid' | 'social-proof' | 'minimalist';
  status: 'queued' | 'generating' | 'complete' | 'error';
  generatedCode?: string;
  previewHtml?: string;
  generationTime?: number;
  metadata?: Record<string, any>;
  createdAt: string;
}

export interface Agent {
  id: string;
  name: string;
  role: string;
  status: 'idle' | 'active' | 'queued' | 'complete' | 'error';
  progress: number;
  currentTask?: string;
  metadata?: Record<string, any>;
  createdAt: string;
}

export interface ChatMessage {
  id: string;
  projectId: string;
  sender: 'user' | 'system' | 'agent';
  senderName?: string;
  content: string;
  metadata?: Record<string, any>;
  createdAt: string;
}

export interface WebSocketState {
  isConnected: boolean;
  lastMessage?: any;
  connectionStatus: 'connecting' | 'connected' | 'disconnected' | 'error';
  reconnectAttempts: number;
}

export interface GenerationState {
  isGenerating: boolean;
  currentProjectId?: string;
  activeGenerations: string[];
  generationProgress: Record<string, number>;
  estimatedCompletionTime?: number;
}

export interface UIState {
  theme: 'light' | 'dark' | 'system';
  sidebarCollapsed: boolean;
  activePanel: 'agents' | 'chat' | 'previews';
  selectedPreview?: string;
  viewMode: 'preview' | 'code';
  autoRefresh: boolean;
  notifications: Notification[];
}

export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  timestamp: number;
  read: boolean;
  actions?: Array<{
    label: string;
    action: () => void;
  }>;
}

// Store interface
interface AppStore {
  // User state
  user: User | null;
  isAuthenticated: boolean;
  setUser: (user: User | null) => void;
  logout: () => void;

  // Projects state
  projects: Project[];
  currentProject: Project | null;
  setProjects: (projects: Project[]) => void;
  setCurrentProject: (project: Project | null) => void;
  addProject: (project: Project) => void;
  updateProject: (id: string, updates: Partial<Project>) => void;

  // Previews state
  previews: Preview[];
  setPreviews: (previews: Preview[]) => void;
  addPreview: (preview: Preview) => void;
  updatePreview: (id: string, updates: Partial<Preview>) => void;
  getPreviewsByProject: (projectId: string) => Preview[];

  // Agents state
  agents: Agent[];
  setAgents: (agents: Agent[]) => void;
  updateAgent: (id: string, updates: Partial<Agent>) => void;
  getAgentByName: (name: string) => Agent | undefined;

  // Chat state
  messages: ChatMessage[];
  setMessages: (messages: ChatMessage[]) => void;
  addMessage: (message: ChatMessage) => void;
  clearMessages: () => void;

  // WebSocket state
  websocket: WebSocketState;
  setWebSocketState: (state: Partial<WebSocketState>) => void;
  sendWebSocketMessage: (message: any) => void;

  // Generation state
  generation: GenerationState;
  setGenerationState: (state: Partial<GenerationState>) => void;
  startGeneration: (projectId: string, prompt: string) => void;
  stopGeneration: (projectId: string) => void;

  // UI state
  ui: UIState;
  setUIState: (state: Partial<UIState>) => void;
  addNotification: (notification: Omit<Notification, 'id' | 'timestamp'>) => void;
  removeNotification: (id: string) => void;
  markNotificationRead: (id: string) => void;

  // Actions
  initializeApp: () => Promise<void>;
  refreshData: () => Promise<void>;
  resetStore: () => void;
}

// Create the store
export const useAppStore = create<AppStore>()(
  devtools(
    persist(
      subscribeWithSelector(
        immer((set, get) => ({
          // User state
          user: null,
          isAuthenticated: false,
          setUser: (user) =>
            set((state) => {
              state.user = user;
              state.isAuthenticated = !!user;
            }),
          logout: () =>
            set((state) => {
              state.user = null;
              state.isAuthenticated = false;
              state.projects = [];
              state.currentProject = null;
              state.previews = [];
              state.messages = [];
              state.generation.isGenerating = false;
            }),

          // Projects state
          projects: [],
          currentProject: null,
          setProjects: (projects) =>
            set((state) => {
              state.projects = projects;
            }),
          setCurrentProject: (project) =>
            set((state) => {
              state.currentProject = project;
            }),
          addProject: (project) =>
            set((state) => {
              state.projects.unshift(project);
            }),
          updateProject: (id, updates) =>
            set((state) => {
              const index = state.projects.findIndex((p) => p.id === id);
              if (index !== -1) {
                Object.assign(state.projects[index], updates);
              }
            }),

          // Previews state
          previews: [],
          setPreviews: (previews) =>
            set((state) => {
              state.previews = previews;
            }),
          addPreview: (preview) =>
            set((state) => {
              state.previews.push(preview);
            }),
          updatePreview: (id, updates) =>
            set((state) => {
              const index = state.previews.findIndex((p) => p.id === id);
              if (index !== -1) {
                Object.assign(state.previews[index], updates);
              }
            }),
          getPreviewsByProject: (projectId) =>
            get().previews.filter((p) => p.projectId === projectId),

          // Agents state
          agents: [],
          setAgents: (agents) =>
            set((state) => {
              state.agents = agents;
            }),
          updateAgent: (id, updates) =>
            set((state) => {
              const index = state.agents.findIndex((a) => a.id === id);
              if (index !== -1) {
                Object.assign(state.agents[index], updates);
              }
            }),
          getAgentByName: (name) => get().agents.find((a) => a.name === name),

          // Chat state
          messages: [],
          setMessages: (messages) =>
            set((state) => {
              state.messages = messages;
            }),
          addMessage: (message) =>
            set((state) => {
              state.messages.push(message);
            }),
          clearMessages: () =>
            set((state) => {
              state.messages = [];
            }),

          // WebSocket state
          websocket: {
            isConnected: false,
            connectionStatus: 'disconnected',
            reconnectAttempts: 0,
          },
          setWebSocketState: (state) =>
            set((store) => {
              Object.assign(store.websocket, state);
            }),
          sendWebSocketMessage: (message) => {
            // This will be implemented in the WebSocket hook
            console.log('Sending WebSocket message:', message);
          },

          // Generation state
          generation: {
            isGenerating: false,
            activeGenerations: [],
            generationProgress: {},
          },
          setGenerationState: (state) =>
            set((store) => {
              Object.assign(store.generation, state);
            }),
          startGeneration: (projectId, prompt) =>
            set((state) => {
              state.generation.isGenerating = true;
              state.generation.currentProjectId = projectId;
              state.generation.activeGenerations.push(projectId);
              state.generation.generationProgress[projectId] = 0;
            }),
          stopGeneration: (projectId) =>
            set((state) => {
              state.generation.activeGenerations = state.generation.activeGenerations.filter(
                (id) => id !== projectId
              );
              if (state.generation.activeGenerations.length === 0) {
                state.generation.isGenerating = false;
                state.generation.currentProjectId = undefined;
              }
            }),

          // UI state
          ui: {
            theme: 'system',
            sidebarCollapsed: false,
            activePanel: 'chat',
            viewMode: 'preview',
            autoRefresh: true,
            notifications: [],
          },
          setUIState: (state) =>
            set((store) => {
              Object.assign(store.ui, state);
            }),
          addNotification: (notification) =>
            set((state) => {
              const newNotification: Notification = {
                ...notification,
                id: Math.random().toString(36).substr(2, 9),
                timestamp: Date.now(),
                read: false,
              };
              state.ui.notifications.unshift(newNotification);
            }),
          removeNotification: (id) =>
            set((state) => {
              state.ui.notifications = state.ui.notifications.filter((n) => n.id !== id);
            }),
          markNotificationRead: (id) =>
            set((state) => {
              const notification = state.ui.notifications.find((n) => n.id === id);
              if (notification) {
                notification.read = true;
              }
            }),

          // Actions
          initializeApp: async () => {
            // Initialize app data
            console.log('Initializing app...');
          },
          refreshData: async () => {
            // Refresh all data
            console.log('Refreshing data...');
          },
          resetStore: () =>
            set((state) => {
              // Reset all state to initial values
              state.user = null;
              state.isAuthenticated = false;
              state.projects = [];
              state.currentProject = null;
              state.previews = [];
              state.agents = [];
              state.messages = [];
              state.generation = {
                isGenerating: false,
                activeGenerations: [],
                generationProgress: {},
              };
              state.ui.notifications = [];
            }),
        }))
      ),
      {
        name: 'ui-studio-store',
        partialize: (state) => ({
          user: state.user,
          isAuthenticated: state.isAuthenticated,
          ui: {
            theme: state.ui.theme,
            sidebarCollapsed: state.ui.sidebarCollapsed,
          },
        }),
      }
    ),
    {
      name: 'ui-studio-store',
    }
  )
);

// Selectors for optimized re-renders
export const useUser = () => useAppStore((state) => state.user);
export const useIsAuthenticated = () => useAppStore((state) => state.isAuthenticated);
export const useProjects = () => useAppStore((state) => state.projects);
export const useCurrentProject = () => useAppStore((state) => state.currentProject);
export const usePreviews = () => useAppStore((state) => state.previews);
export const useAgents = () => useAppStore((state) => state.agents);
export const useMessages = () => useAppStore((state) => state.messages);
export const useWebSocket = () => useAppStore((state) => state.websocket);
export const useGeneration = () => useAppStore((state) => state.generation);
export const useUI = () => useAppStore((state) => state.ui);
