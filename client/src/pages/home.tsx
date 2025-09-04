import React, { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Progress } from '../components/ui/progress';
import { 
  Brain, 
  Zap, 
  Eye, 
  Code, 
  Download, 
  Play, 
  Pause, 
  RefreshCw,
  Users,
  Activity,
  CheckCircle,
  Clock,
  AlertCircle
} from 'lucide-react';

// API functions
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = {
  async request(endpoint: string, options: RequestInit = {}) {
    const token = localStorage.getItem('token');
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
        ...options.headers,
      },
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }
    
    return response.json();
  },

  // Auth
  async register(email: string, password: string, fullName: string) {
    return this.request('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
  },

  async login(email: string, password: string) {
    return this.request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  },

  // Projects
  async getProjects() {
    return this.request('/api/projects');
  },

  async createProject(name: string, description?: string) {
    return this.request('/api/projects', {
      method: 'POST',
      body: JSON.stringify({ name, description }),
    });
  },

  // Previews
  async getPreviews(projectId: string) {
    return this.request(`/api/projects/${projectId}/previews`);
  },

  async startGeneration(projectId: string, prompt: string) {
    return this.request(`/api/projects/${projectId}/generate`, {
      method: 'POST',
      body: JSON.stringify({ prompt }),
    });
  },

  // Agents
  async getAgents() {
    return this.request('/api/agents');
  },

  // Messages
  async getMessages(projectId: string) {
    return this.request(`/api/projects/${projectId}/messages`);
  },

  async sendMessage(projectId: string, content: string, sender: string = 'user') {
    return this.request(`/api/projects/${projectId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ sender, content }),
    });
  },
};

// WebSocket hook
function useWebSocket(projectId: string) {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<any>(null);

  useEffect(() => {
    if (!projectId) {
      setIsConnected(false);
      return;
    }
    
    // Check if user is authenticated
    const token = localStorage.getItem('token');
    if (!token) {
      setIsConnected(false);
      return;
    }
    
    const wsUrl = API_BASE.replace('http://', 'ws://').replace('https://', 'wss://');
    const ws = new WebSocket(`${wsUrl}/api/ws/${projectId}`);
    
    ws.onopen = () => {
      console.log('WebSocket connected to project:', projectId);
      setIsConnected(true);
    };
    
    ws.onclose = (event) => {
      console.log('WebSocket disconnected:', event.code, event.reason);
      setIsConnected(false);
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setIsConnected(false);
    };
    
    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        console.log('WebSocket message received:', message);
        setLastMessage(message);
      } catch (error) {
        console.error('WebSocket message parse error:', error);
      }
    };

    return () => {
      console.log('WebSocket cleanup for project:', projectId);
      ws.close();
    };
  }, [projectId]);

  return { isConnected, lastMessage };
}

// Auth component
function AuthForm() {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('test@example.com');
  const [password, setPassword] = useState('password123');
  const [fullName, setFullName] = useState('Test User');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    
    try {
      console.log('Attempting auth:', { isLogin, email, password, fullName });
      const response = isLogin 
        ? await api.login(email, password)
        : await api.register(email, password, fullName);
      
      console.log('Auth response:', response);
      if (response.access_token) {
        localStorage.setItem('token', response.access_token);
        console.log('Token stored, reloading page...');
        window.location.reload();
      } else {
        throw new Error('No access token received');
      }
    } catch (error) {
      console.error('Auth error:', error);
      alert(`Authentication failed: ${error}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="w-full max-w-md mx-auto">
      <CardHeader>
        <CardTitle className="text-2xl text-center">
          {isLogin ? 'Welcome Back' : 'Create Account'}
        </CardTitle>
        <CardDescription className="text-center">
          {isLogin ? 'Sign in to your account' : 'Sign up for a new account'}
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="text-sm font-medium">Full Name</label>
              <Input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required={!isLogin}
                className="mt-1"
              />
            </div>
          )}
          
          <div>
            <label className="text-sm font-medium">Email</label>
            <Input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="mt-1"
            />
          </div>
          
          <div>
            <label className="text-sm font-medium">Password</label>
            <Input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="mt-1"
            />
          </div>
          
          <Button type="submit" className="w-full" disabled={isLoading}>
            {isLoading ? 'Loading...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </Button>
          
          <Button
            type="button"
            variant="ghost"
            className="w-full"
            onClick={() => setIsLogin(!isLogin)}
          >
            {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

// Main dashboard component
function Dashboard() {
  const [currentProject, setCurrentProject] = useState<any>(null);
  const [prompt, setPrompt] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const queryClient = useQueryClient();

  // Queries
  const { data: projects = [] } = useQuery({
    queryKey: ['projects'],
    queryFn: api.getProjects,
  });

  const { data: agents = [] } = useQuery({
    queryKey: ['agents'],
    queryFn: api.getAgents,
  });

  const { data: previews = [] } = useQuery({
    queryKey: ['previews', currentProject?.id],
    queryFn: () => api.getPreviews(currentProject.id),
    enabled: !!currentProject,
  });

  const { data: messages = [] } = useQuery({
    queryKey: ['messages', currentProject?.id],
    queryFn: () => api.getMessages(currentProject.id),
    enabled: !!currentProject,
  });

  // WebSocket connection - only connect when we have a project and user is authenticated
  const { isConnected, lastMessage } = useWebSocket(currentProject?.id || '');

  // Mutations
  const createProjectMutation = useMutation({
    mutationFn: ({ name, description }: { name: string; description?: string }) =>
      api.createProject(name, description),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });

  const startGenerationMutation = useMutation({
    mutationFn: ({ projectId, prompt }: { projectId: string; prompt: string }) =>
      api.startGeneration(projectId, prompt),
    onSuccess: () => {
      setIsGenerating(true);
      queryClient.invalidateQueries({ queryKey: ['previews'] });
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    },
  });

  const sendMessageMutation = useMutation({
    mutationFn: ({ projectId, content }: { projectId: string; content: string }) =>
      api.sendMessage(projectId, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['messages'] });
    },
  });

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      if (lastMessage.type === 'preview_update') {
        queryClient.invalidateQueries({ queryKey: ['previews'] });
      }
      if (lastMessage.type === 'agent_update') {
        queryClient.invalidateQueries({ queryKey: ['agents'] });
      }
    }
  }, [lastMessage, queryClient]);

  // Create default project
  useEffect(() => {
    if (projects.length === 0 && !currentProject && !createProjectMutation.isPending) {
      createProjectMutation.mutate({
        name: 'My UI Project',
        description: 'AI-generated UI designs',
      });
    } else if (projects.length > 0 && !currentProject) {
      setCurrentProject(projects[0]);
    }
  }, [projects, currentProject, createProjectMutation.isPending]);

  const handleStartGeneration = () => {
    if (currentProject && prompt.trim()) {
      startGenerationMutation.mutate({
      projectId: currentProject.id,
        prompt: prompt.trim(),
      });
    }
  };

  const completedPreviews = previews.filter((p: any) => p.status === 'complete').length;
  const totalPreviews = previews.length || 4;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                <Brain className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">UI Design Studio</h1>
                <p className="text-sm text-gray-500">AI-Powered UI Generation</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                <span className="text-sm text-gray-600">
                  {isConnected ? 'Connected' : 'Disconnected'}
                </span>
                {currentProject && (
                  <span className="text-xs text-gray-500">
                    ({currentProject.name})
                  </span>
                )}
              </div>
              
              <Button
                variant="outline"
                onClick={() => {
                  console.log('Current state:', {
                    isConnected,
                    currentProject: currentProject?.id,
                    token: localStorage.getItem('token') ? 'Present' : 'None'
                  });
                }}
              >
                Debug
              </Button>
              
              <Button
                variant="outline"
                onClick={() => {
                  localStorage.removeItem('token');
                  window.location.reload();
                }}
              >
                Logout
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs defaultValue="generation" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="generation">Generation</TabsTrigger>
            <TabsTrigger value="previews">Previews</TabsTrigger>
            <TabsTrigger value="agents">Agents</TabsTrigger>
            <TabsTrigger value="chat">Chat</TabsTrigger>
          </TabsList>

          {/* Generation Tab */}
          <TabsContent value="generation" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Zap className="w-5 h-5" />
                  <span>AI UI Generation</span>
                </CardTitle>
                <CardDescription>
                  Describe your UI requirements and let AI generate multiple design variations
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Describe your UI</label>
                  <Input
                    placeholder="e.g., Create a modern landing page for a SaaS product with hero section, features, and pricing"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    className="h-12"
          />
        </div>

                <Button
                  onClick={handleStartGeneration}
                  disabled={!prompt.trim() || isGenerating}
                  className="w-full h-12"
                >
                  {isGenerating ? (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Play className="w-4 h-4 mr-2" />
                      Generate UI
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>

            {/* Progress */}
            {isGenerating && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <Activity className="w-5 h-5" />
                    <span>Generation Progress</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium">Overall Progress</span>
                      <span className="text-sm text-gray-500">{completedPreviews}/{totalPreviews} Complete</span>
                    </div>
                    <Progress value={(completedPreviews / totalPreviews) * 100} className="h-2" />
        </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Previews Tab */}
          <TabsContent value="previews" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {previews.map((preview: any) => (
                <Card key={preview.id} className="overflow-hidden">
                  <CardHeader className="pb-3">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-lg">{preview.name}</CardTitle>
                      <Badge variant={preview.status === 'complete' ? 'default' : 'secondary'}>
                        {preview.status}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {preview.status === 'complete' ? (
                      <div className="space-y-3">
                        <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden">
                          {preview.preview_html && (
                            <iframe
                              srcDoc={preview.preview_html}
                              className="w-full h-full border-0"
                              sandbox="allow-scripts allow-same-origin"
                              title={`Preview: ${preview.name}`}
                            />
                          )}
      </div>

                        <div className="flex space-x-2">
                          <Button size="sm" variant="outline" className="flex-1">
                            <Eye className="w-4 h-4 mr-2" />
                            View
                          </Button>
                          <Button size="sm" variant="outline" className="flex-1">
                            <Code className="w-4 h-4 mr-2" />
                            Code
                          </Button>
                          <Button size="sm" variant="outline" className="flex-1">
                            <Download className="w-4 h-4 mr-2" />
                            Export
                          </Button>
          </div>
          </div>
                    ) : (
                      <div className="aspect-video bg-gray-100 rounded-lg flex items-center justify-center">
                        <div className="text-center">
                          <RefreshCw className="w-8 h-8 text-gray-400 animate-spin mx-auto mb-2" />
                          <p className="text-sm text-gray-500">Generating...</p>
          </div>
        </div>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Agents Tab */}
          <TabsContent value="agents" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {agents.map((agent: any) => (
                <Card key={agent.id}>
                  <CardHeader className="pb-3">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{agent.role}</CardTitle>
                      <Badge variant={agent.status === 'active' ? 'default' : 'secondary'}>
                        {agent.status}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-sm">
                        <span>Progress</span>
                        <span>{agent.progress}%</span>
                      </div>
                      <Progress value={agent.progress} className="h-2" />
          </div>
                    
                    {agent.current_task && (
                      <p className="text-sm text-gray-600">{agent.current_task}</p>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Chat Tab */}
          <TabsContent value="chat" className="space-y-6">
            <Card className="h-96 flex flex-col">
              <CardHeader>
                <CardTitle>Project Chat</CardTitle>
                <CardDescription>Communicate with the AI agents</CardDescription>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col">
                <div className="flex-1 space-y-2 overflow-y-auto mb-4">
                  {messages.map((message: any) => (
                    <div key={message.id} className="flex space-x-2">
                      <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                        <Users className="w-4 h-4 text-blue-600" />
                      </div>
                      <div className="flex-1">
                        <p className="text-sm font-medium">{message.sender_name || message.sender}</p>
                        <p className="text-sm text-gray-600">{message.content}</p>
          </div>
        </div>
                  ))}
                </div>
                
                <div className="flex space-x-2">
                  <Input
                    placeholder="Type your message..."
                    onKeyPress={(e) => {
                      if (e.key === 'Enter' && e.currentTarget.value.trim()) {
                        sendMessageMutation.mutate({
                          projectId: currentProject.id,
                          content: e.currentTarget.value,
                        });
                        e.currentTarget.value = '';
                      }
                    }}
                  />
                  <Button
                    onClick={() => {
                      const input = document.querySelector('input[placeholder="Type your message..."]') as HTMLInputElement;
                      if (input?.value.trim()) {
                        sendMessageMutation.mutate({
                          projectId: currentProject.id,
                          content: input.value,
                        });
                        input.value = '';
                      }
                    }}
                  >
                    Send
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

// Main Home component
export default function Home() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    setIsAuthenticated(!!token);
  }, []);

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center p-4">
        <AuthForm />
      </div>
    );
  }

  return <Dashboard />;
}