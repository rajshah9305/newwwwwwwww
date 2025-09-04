/**
 * Real-time Collaboration Component
 * Advanced collaboration features with live cursors, presence, and conflict resolution
 */

import React, { useEffect, useRef, useState, useCallback } from 'react';
import { useAppStore } from '../store';
import { useWebSocketEnhanced } from '../hooks/use-websocket-enhanced';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from './ui/avatar';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';
import { Users, Eye, Edit3, MessageSquare, Zap } from 'lucide-react';
import { cn } from '../lib/utils';

interface Collaborator {
  id: string;
  name: string;
  avatar?: string;
  status: 'online' | 'away' | 'offline';
  currentActivity: 'viewing' | 'editing' | 'generating' | 'idle';
  cursor?: {
    x: number;
    y: number;
    element?: string;
  };
  lastSeen: number;
}

interface CollaborationState {
  collaborators: Collaborator[];
  activeUsers: number;
  isLiveMode: boolean;
  conflictResolution: 'auto' | 'manual';
  presenceEnabled: boolean;
}

interface RealTimeCollaborationProps {
  projectId: string;
  className?: string;
}

export function RealTimeCollaboration({ projectId, className }: RealTimeCollaborationProps) {
  const [collaborationState, setCollaborationState] = useState<CollaborationState>({
    collaborators: [],
    activeUsers: 0,
    isLiveMode: false,
    conflictResolution: 'auto',
    presenceEnabled: true,
  });

  const [isExpanded, setIsExpanded] = useState(false);
  const [showCursors, setShowCursors] = useState(true);
  const [showPresence, setShowPresence] = useState(true);

  const { user, setUIState } = useAppStore();
  const cursorRefs = useRef<Map<string, HTMLDivElement>>(new Map());
  const presenceTimeoutRef = useRef<Map<string, NodeJS.Timeout>>(new Map());

  // WebSocket connection for real-time collaboration
  const { isConnected, sendMessage, lastMessage } = useWebSocketEnhanced({
    url: `ws://localhost:8000/api/ws/${projectId}`,
    reconnectInterval: 3000,
    maxReconnectAttempts: 5,
    heartbeatInterval: 30000,
  });

  // Handle incoming collaboration messages
  useEffect(() => {
    if (!lastMessage) return;

    switch (lastMessage.type) {
      case 'collaborator_joined':
        handleCollaboratorJoined(lastMessage.data);
        break;
      case 'collaborator_left':
        handleCollaboratorLeft(lastMessage.data);
        break;
      case 'cursor_update':
        handleCursorUpdate(lastMessage.data);
        break;
      case 'activity_update':
        handleActivityUpdate(lastMessage.data);
        break;
      case 'presence_update':
        handlePresenceUpdate(lastMessage.data);
        break;
      case 'conflict_detected':
        handleConflictDetected(lastMessage.data);
        break;
    }
  }, [lastMessage]);

  // Send presence updates
  useEffect(() => {
    if (!isConnected || !user) return;

    const interval = setInterval(() => {
      sendMessage({
        type: 'presence_update',
        data: {
          userId: user.id,
          name: user.fullName,
          status: 'online',
          currentActivity: 'viewing',
          timestamp: Date.now(),
        },
      });
    }, 10000); // Send every 10 seconds

    return () => clearInterval(interval);
  }, [isConnected, user, sendMessage]);

  // Handle mouse movement for cursor tracking
  const handleMouseMove = useCallback((event: MouseEvent) => {
    if (!isConnected || !user || !showCursors) return;

    sendMessage({
      type: 'cursor_update',
      data: {
        userId: user.id,
        x: event.clientX,
        y: event.clientY,
        element: (event.target as Element)?.tagName,
        timestamp: Date.now(),
      },
    });
  }, [isConnected, user, sendMessage, showCursors]);

  // Add mouse move listener
  useEffect(() => {
    if (collaborationState.isLiveMode) {
      document.addEventListener('mousemove', handleMouseMove);
      return () => document.removeEventListener('mousemove', handleMouseMove);
    }
  }, [collaborationState.isLiveMode, handleMouseMove]);

  const handleCollaboratorJoined = (data: any) => {
    setCollaborationState(prev => ({
      ...prev,
      collaborators: [...prev.collaborators.filter(c => c.id !== data.userId), {
        id: data.userId,
        name: data.name,
        avatar: data.avatar,
        status: 'online',
        currentActivity: 'viewing',
        lastSeen: Date.now(),
      }],
      activeUsers: prev.activeUsers + 1,
    }));
  };

  const handleCollaboratorLeft = (data: any) => {
    setCollaborationState(prev => ({
      ...prev,
      collaborators: prev.collaborators.filter(c => c.id !== data.userId),
      activeUsers: Math.max(0, prev.activeUsers - 1),
    }));
  };

  const handleCursorUpdate = (data: any) => {
    if (!showCursors) return;

    setCollaborationState(prev => ({
      ...prev,
      collaborators: prev.collaborators.map(collaborator =>
        collaborator.id === data.userId
          ? {
              ...collaborator,
              cursor: {
                x: data.x,
                y: data.y,
                element: data.element,
              },
              lastSeen: Date.now(),
            }
          : collaborator
      ),
    }));
  };

  const handleActivityUpdate = (data: any) => {
    setCollaborationState(prev => ({
      ...prev,
      collaborators: prev.collaborators.map(collaborator =>
        collaborator.id === data.userId
          ? {
              ...collaborator,
              currentActivity: data.activity,
              lastSeen: Date.now(),
            }
          : collaborator
      ),
    }));
  };

  const handlePresenceUpdate = (data: any) => {
    setCollaborationState(prev => ({
      ...prev,
      collaborators: prev.collaborators.map(collaborator =>
        collaborator.id === data.userId
          ? {
              ...collaborator,
              status: data.status,
              currentActivity: data.currentActivity,
              lastSeen: data.timestamp,
            }
          : collaborator
      ),
    }));
  };

  const handleConflictDetected = (data: any) => {
    // Handle conflict resolution
    console.log('Conflict detected:', data);
  };

  const toggleLiveMode = () => {
    const newLiveMode = !collaborationState.isLiveMode;
    setCollaborationState(prev => ({
      ...prev,
      isLiveMode: newLiveMode,
    }));

    if (newLiveMode) {
      sendMessage({
        type: 'join_collaboration',
        data: {
          userId: user?.id,
          name: user?.fullName,
          timestamp: Date.now(),
        },
      });
    } else {
      sendMessage({
        type: 'leave_collaboration',
        data: {
          userId: user?.id,
          timestamp: Date.now(),
        },
      });
    }
  };

  const getActivityIcon = (activity: string) => {
    switch (activity) {
      case 'viewing':
        return <Eye className="w-3 h-3" />;
      case 'editing':
        return <Edit3 className="w-3 h-3" />;
      case 'generating':
        return <Zap className="w-3 h-3" />;
      default:
        return <MessageSquare className="w-3 h-3" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'online':
        return 'bg-green-500';
      case 'away':
        return 'bg-yellow-500';
      case 'offline':
        return 'bg-gray-400';
      default:
        return 'bg-gray-400';
    }
  };

  return (
    <div className={cn("relative", className)}>
      {/* Collaboration Toggle Button */}
      <Button
        variant={collaborationState.isLiveMode ? "default" : "outline"}
        size="sm"
        onClick={toggleLiveMode}
        className="relative"
      >
        <Users className="w-4 h-4 mr-2" />
        {collaborationState.activeUsers > 0 && (
          <Badge variant="secondary" className="ml-2">
            {collaborationState.activeUsers}
          </Badge>
        )}
      </Button>

      {/* Live Cursors Overlay */}
      {collaborationState.isLiveMode && showCursors && (
        <div className="fixed inset-0 pointer-events-none z-50">
          {collaborationState.collaborators
            .filter(c => c.id !== user?.id && c.cursor)
            .map(collaborator => (
              <div
                key={collaborator.id}
                ref={el => {
                  if (el) cursorRefs.current.set(collaborator.id, el);
                }}
                className="absolute pointer-events-none transition-all duration-100"
                style={{
                  left: collaborator.cursor?.x || 0,
                  top: collaborator.cursor?.y || 0,
                }}
              >
                <div className="flex items-center space-x-1">
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                  <div className="bg-blue-500 text-white text-xs px-2 py-1 rounded">
                    {collaborator.name}
                  </div>
                </div>
              </div>
            ))}
        </div>
      )}

      {/* Collaborators Panel */}
      {isExpanded && (
        <div className="absolute top-12 right-0 w-80 bg-background border rounded-lg shadow-lg z-40">
          <div className="p-4 border-b">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold">Active Collaborators</h3>
              <div className="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowCursors(!showCursors)}
                >
                  {showCursors ? 'Hide' : 'Show'} Cursors
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowPresence(!showPresence)}
                >
                  {showPresence ? 'Hide' : 'Show'} Presence
                </Button>
              </div>
            </div>
          </div>

          <div className="p-4 space-y-3 max-h-64 overflow-y-auto">
            {collaborationState.collaborators.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-4">
                No active collaborators
              </p>
            ) : (
              collaborationState.collaborators.map(collaborator => (
                <div
                  key={collaborator.id}
                  className="flex items-center space-x-3 p-2 rounded-lg hover:bg-muted/50"
                >
                  <div className="relative">
                    <Avatar className="w-8 h-8">
                      <AvatarImage src={collaborator.avatar} />
                      <AvatarFallback>
                        {collaborator.name.charAt(0).toUpperCase()}
                      </AvatarFallback>
                    </Avatar>
                    <div
                      className={cn(
                        "absolute -bottom-1 -right-1 w-3 h-3 rounded-full border-2 border-background",
                        getStatusColor(collaborator.status)
                      )}
                    />
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2">
                      <p className="text-sm font-medium truncate">
                        {collaborator.name}
                      </p>
                      {collaborator.currentActivity !== 'idle' && (
                        <TooltipProvider>
                          <Tooltip>
                            <TooltipTrigger>
                              {getActivityIcon(collaborator.currentActivity)}
                            </TooltipTrigger>
                            <TooltipContent>
                              <p className="capitalize">{collaborator.currentActivity}</p>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                      )}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {collaborator.status === 'online' ? 'Online' : 'Away'}
                    </p>
                  </div>
                </div>
              ))
            )}
          </div>

          <div className="p-4 border-t bg-muted/50">
            <div className="flex items-center justify-between text-xs text-muted-foreground">
              <span>Connection: {isConnected ? 'Connected' : 'Disconnected'}</span>
              <span>Live Mode: {collaborationState.isLiveMode ? 'On' : 'Off'}</span>
            </div>
          </div>
        </div>
      )}

      {/* Expand/Collapse Button */}
      <Button
        variant="ghost"
        size="sm"
        onClick={() => setIsExpanded(!isExpanded)}
        className="ml-2"
      >
        {isExpanded ? '−' : '+'}
      </Button>
    </div>
  );
}
