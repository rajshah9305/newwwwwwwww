/**
 * WebSocket Message Types
 * Type definitions for real-time communication
 */

export interface WebSocketMessage {
  type: string;
  data: any;
  timestamp?: number;
}

export interface AgentUpdateMessage extends WebSocketMessage {
  type: 'agent_update';
  data: {
    agent: string;
    status: 'idle' | 'active' | 'queued' | 'complete' | 'error';
    progress: number;
    task: string;
  };
}

export interface PreviewUpdateMessage extends WebSocketMessage {
  type: 'preview_update';
  data: {
    previewType: 'hero-focused' | 'feature-grid' | 'social-proof' | 'minimalist';
    status: 'queued' | 'generating' | 'complete' | 'error';
    code?: string;
    html?: string;
    generationTime?: number;
  };
}

export interface GenerationStartedMessage extends WebSocketMessage {
  type: 'generation_started';
  data: {
    project_id: string;
    prompt: string;
  };
}

export interface GenerationCompleteMessage extends WebSocketMessage {
  type: 'generation_complete';
  data: {
    project_id: string;
    results: any[];
  };
}

export interface SystemMessage extends WebSocketMessage {
  type: 'system_message';
  data: {
    message: string;
    level: 'info' | 'warning' | 'error' | 'success';
  };
}

export interface ErrorMessage extends WebSocketMessage {
  type: 'error';
  data: {
    error: string;
    details?: string;
  };
}

export interface PingMessage extends WebSocketMessage {
  type: 'ping';
  data: {};
}

export interface PongMessage extends WebSocketMessage {
  type: 'pong';
  data: {};
}

export interface ConnectionEstablishedMessage extends WebSocketMessage {
  type: 'connection_established';
  data: {
    project_id: string;
    message: string;
  };
}

// Union type for all possible WebSocket messages
export type AnyWebSocketMessage = 
  | AgentUpdateMessage
  | PreviewUpdateMessage
  | GenerationStartedMessage
  | GenerationCompleteMessage
  | SystemMessage
  | ErrorMessage
  | PingMessage
  | PongMessage
  | ConnectionEstablishedMessage;
