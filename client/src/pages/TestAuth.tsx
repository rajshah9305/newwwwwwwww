import React, { useState } from 'react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function TestAuth() {
  const [email, setEmail] = useState('test@example.com');
  const [password, setPassword] = useState('password123');
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const testLogin = async () => {
    try {
      setError(null);
      setResult(null);
      
      console.log('Testing login with:', { email, password });
      console.log('API Base:', API_BASE);
      
      const response = await fetch(`${API_BASE}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });
      
      console.log('Response status:', response.status);
      console.log('Response headers:', Object.fromEntries(response.headers.entries()));
      
      const data = await response.json();
      console.log('Response data:', data);
      
      if (response.ok) {
        setResult(data);
        if (data.access_token) {
          localStorage.setItem('token', data.access_token);
          console.log('Token stored successfully');
        }
      } else {
        setError(`Error: ${response.status} - ${data.detail || 'Unknown error'}`);
      }
    } catch (err) {
      console.error('Login error:', err);
      setError(`Network error: ${err}`);
    }
  };

  const testProjects = async () => {
    try {
      setError(null);
      const token = localStorage.getItem('token');
      console.log('Testing projects with token:', token);
      
      const response = await fetch(`${API_BASE}/api/projects`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      
      const data = await response.json();
      console.log('Projects response:', data);
      setResult(data);
    } catch (err) {
      console.error('Projects error:', err);
      setError(`Error: ${err}`);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>Auth Test</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="text-sm font-medium">Email</label>
            <Input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1"
            />
          </div>
          
          <div>
            <label className="text-sm font-medium">Password</label>
            <Input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1"
            />
          </div>
          
          <div className="space-x-2">
            <Button onClick={testLogin}>Test Login</Button>
            <Button onClick={testProjects} variant="outline">Test Projects</Button>
          </div>
          
          {error && (
            <div className="p-3 bg-red-100 border border-red-300 rounded text-red-700">
              {error}
            </div>
          )}
          
          {result && (
            <div className="p-3 bg-green-100 border border-green-300 rounded">
              <pre className="text-xs overflow-auto">
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          )}
          
          <div className="text-xs text-gray-500">
            <p>API Base: {API_BASE}</p>
            <p>Token: {localStorage.getItem('token') ? 'Present' : 'None'}</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
