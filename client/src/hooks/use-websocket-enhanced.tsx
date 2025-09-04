/**
 * Enhanced WebSocket Hook
 * Advanced real-time communication with reconnection, heartbeat, and message queuing
 */

import { useEffect, useRef, useCallback, useState } from 'react';
import { useAppStore } from '../store';
import { WebSocketMessage } from '../types/websocket';

interface WebSocketOptions {
  url: string;
  protocols?: string[];
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
  heartbeatInterval?: number;
  messageQueueSize?: number;
}

interface WebSocketHook {
  isConnected: boolean;
  connectionStatus: 'connecting' | 'connected' | 'disconnected' | 'error';
  lastMessage: WebSocketMessage | null;
  sendMessage: (message: any) => void;
  reconnect: () => void;
  disconnect: () => void;
  error: string | null;
}

export function useWebSocketEnhanced(options: WebSocketOptions): WebSocketHook {
  const {
    url,
    protocols = [],
    reconnectInterval = 3000,
    maxReconnectAttempts = 5,
    heartbeatInterval = 30000,
    messageQueueSize = 100,
  } = options;

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const heartbeatTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const messageQueueRef = useRef<any[]>([]);
  const reconnectAttemptsRef = useRef(0);
  const isManualDisconnectRef = useRef(false);

  const [isConnected, setIsConnected] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('disconnected');
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);
  const [error, setError] = useState<string | null>(null);

  const { setWebSocketState, addNotification } = useAppStore();

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      setConnectionStatus('connecting');
      setError(null);

      const ws = new WebSocket(url, protocols);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        setConnectionStatus('connected');
        reconnectAttemptsRef.current = 0;
        isManualDisconnectRef.current = false;

        // Send queued messages
        while (messageQueueRef.current.length > 0) {
          const message = messageQueueRef.current.shift();
          ws.send(JSON.stringify(message));
        }

        // Start heartbeat
        startHeartbeat();

        // Update store
        setWebSocketState({
          isConnected: true,
          connectionStatus: 'connected',
          reconnectAttempts: 0,
        });

        addNotification({
          type: 'success',
          title: 'Connected',
          message: 'Real-time connection established',
        });
      };

      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          setLastMessage(message);
          handleWebSocketMessage(message);
        } catch (err) {
          console.error('Failed to parse WebSocket message:', err);
          setError('Invalid message format');
        }
      };

      ws.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason);
        setIsConnected(false);
        setConnectionStatus('disconnected');
        stopHeartbeat();

        // Update store
        setWebSocketState({
          isConnected: false,
          connectionStatus: 'disconnected',
        });

        // Attempt reconnection if not manual disconnect
        if (!isManualDisconnectRef.current && reconnectAttemptsRef.current < maxReconnectAttempts) {
          scheduleReconnect();
        } else if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
          setConnectionStatus('error');
          setError('Max reconnection attempts reached');
          addNotification({
            type: 'error',
            title: 'Connection Failed',
            message: 'Unable to establish real-time connection',
          });
        }
      };

      ws.onerror = (event) => {
        console.error('WebSocket error:', event);
        setError('WebSocket connection error');
        setConnectionStatus('error');
      };

    } catch (err) {
      console.error('Failed to create WebSocket:', err);
      setError('Failed to create WebSocket connection');
      setConnectionStatus('error');
    }
  }, [url, protocols, maxReconnectAttempts, setWebSocketState, addNotification]);

  const disconnect = useCallback(() => {
    isManualDisconnectRef.current = true;
    stopHeartbeat();
    
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    setConnectionStatus('disconnected');
    setWebSocketState({
      isConnected: false,
      connectionStatus: 'disconnected',
    });
  }, [setWebSocketState]);

  const reconnect = useCallback(() => {
    disconnect();
    reconnectAttemptsRef.current = 0;
    setTimeout(connect, 1000);
  }, [disconnect, connect]);

  const scheduleReconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }

    reconnectAttemptsRef.current += 1;
    const delay = reconnectInterval * Math.pow(2, reconnectAttemptsRef.current - 1);

    reconnectTimeoutRef.current = setTimeout(() => {
      if (!isManualDisconnectRef.current) {
        connect();
      }
    }, delay);

    setWebSocketState({
      reconnectAttempts: reconnectAttemptsRef.current,
    });
  }, [connect, reconnectInterval, setWebSocketState]);

  const startHeartbeat = useCallback(() => {
    if (heartbeatTimeoutRef.current) {
      clearTimeout(heartbeatTimeoutRef.current);
    }

    heartbeatTimeoutRef.current = setTimeout(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'ping' }));
        startHeartbeat();
      }
    }, heartbeatInterval);
  }, [heartbeatInterval]);

  const stopHeartbeat = useCallback(() => {
    if (heartbeatTimeoutRef.current) {
      clearTimeout(heartbeatTimeoutRef.current);
      heartbeatTimeoutRef.current = null;
    }
  }, []);

  const sendMessage = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      // Queue message if not connected
      if (messageQueueRef.current.length < messageQueueSize) {
        messageQueueRef.current.push(message);
      } else {
        console.warn('Message queue full, dropping message');
      }
    }
  }, [messageQueueSize]);

  const handleWebSocketMessage = useCallback((message: WebSocketMessage) => {
    const { setAgents, updateAgent, setPreviews, updatePreview, addMessage, setGenerationState } = useAppStore.getState();

    switch (message.type) {
      case 'agent_update':
        const agentUpdate = message.data;
        const existingAgent = useAppStore.getState().agents.find(a => a.name === agentUpdate.agent);
        if (existingAgent) {
          updateAgent(existingAgent.id, {
            status: agentUpdate.status,
            progress: agentUpdate.progress,
            currentTask: agentUpdate.task,
          });
        }
        break;

      case 'preview_update':
        const previewUpdate = message.data;
        const existingPreview = useAppStore.getState().previews.find(p => p.type === previewUpdate.previewType);
        if (existingPreview) {
          updatePreview(existingPreview.id, {
            status: previewUpdate.status,
            generatedCode: previewUpdate.code,
            previewHtml: previewUpdate.html,
            generationTime: previewUpdate.generationTime,
          });
        }
        break;

      case 'generation_started':
        setGenerationState({
          isGenerating: true,
          currentProjectId: message.data.project_id,
        });
        break;

      case 'generation_complete':
        setGenerationState({
          isGenerating: false,
          currentProjectId: undefined,
        });
        break;

      case 'system_message':
        addNotification({
          type: 'info',
          title: 'System',
          message: message.data.message,
        });
        break;

      case 'error':
        addNotification({
          type: 'error',
          title: 'Error',
          message: message.data.error,
        });
        break;

      case 'pong':
        // Heartbeat response
        break;

      default:
        console.log('Unknown WebSocket message type:', message.type);
    }
  }, []);

  // Initialize connection
  useEffect(() => {
    connect();
    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    isConnected,
    connectionStatus,
    lastMessage,
    sendMessage,
    reconnect,
    disconnect,
    error,
  };
}
