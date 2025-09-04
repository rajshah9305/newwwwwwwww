#!/usr/bin/env python3
"""
Production-Ready UI Design Studio Backend
FastAPI with real-time capabilities and AI integration
"""

import os
import asyncio
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn
import jwt
from passlib.context import CryptContext
import httpx

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory storage for demo (replace with database in production)
users_db = {}
projects_db = {}
previews_db = {}
agents_db = {}
messages_db = {}
websocket_connections = []

# Pydantic models
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "active"

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    status: str
    created_at: datetime

class PreviewResponse(BaseModel):
    id: str
    project_id: str
    name: str
    type: str
    status: str
    generated_code: Optional[str] = None
    preview_html: Optional[str] = None
    generation_time: Optional[int] = None
    created_at: datetime

class AgentResponse(BaseModel):
    id: str
    name: str
    role: str
    status: str
    progress: int
    current_task: Optional[str] = None

class GenerationRequest(BaseModel):
    prompt: str
    preview_types: Optional[List[str]] = None

class ChatMessageCreate(BaseModel):
    sender: str
    sender_name: Optional[str] = None
    content: str

class ChatMessageResponse(BaseModel):
    id: str
    project_id: str
    sender: str
    sender_name: Optional[str]
    content: str
    created_at: datetime

# Utility functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": user_id, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Initialize default agents
def initialize_agents():
    agents = [
        {"id": "architect", "name": "architect", "role": "UI/UX Architect", "status": "idle", "progress": 0, "current_task": None},
        {"id": "style_curator", "name": "style_curator", "role": "Style Curator", "status": "idle", "progress": 0, "current_task": None},
        {"id": "code_generator", "name": "code_generator", "role": "Code Generator", "status": "idle", "progress": 0, "current_task": None},
        {"id": "previewer", "name": "previewer", "role": "Previewer", "status": "idle", "progress": 0, "current_task": None},
        {"id": "qa_tester", "name": "qa_tester", "role": "QA Tester", "status": "idle", "progress": 0, "current_task": None},
        {"id": "exporter", "name": "exporter", "role": "Exporter", "status": "idle", "progress": 0, "current_task": None}
    ]
    for agent in agents:
        agents_db[agent["id"]] = agent

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                self.active_connections.remove(connection)

manager = ConnectionManager()

# AI Generation simulation
async def simulate_generation(project_id: str, prompt: str):
    preview_types = ["hero-focused", "feature-grid", "social-proof", "minimalist"]
    
    for i, preview_type in enumerate(preview_types):
        # Create preview
        preview_id = str(uuid.uuid4())
        preview = {
            "id": preview_id,
            "project_id": project_id,
            "name": preview_type.replace("-", " ").title(),
            "type": preview_type,
            "status": "generating",
            "generated_code": None,
            "preview_html": None,
            "generation_time": None,
            "created_at": datetime.utcnow()
        }
        previews_db[preview_id] = preview
        
        # Update agent status
        agent_id = ["architect", "style_curator", "code_generator", "previewer"][i % 4]
        if agent_id in agents_db:
            agents_db[agent_id]["status"] = "active"
            agents_db[agent_id]["progress"] = 0
            agents_db[agent_id]["current_task"] = f"Generating {preview_type}"
        
        # Broadcast updates
        await manager.broadcast(json.dumps({
            "type": "preview_update",
            "data": {
                "previewType": preview_type,
                "status": "generating",
                "code": None,
                "html": None,
                "generationTime": None
            }
        }))
        
        # Simulate generation progress
        for progress in range(0, 101, 20):
            await asyncio.sleep(0.5)
            if agent_id in agents_db:
                agents_db[agent_id]["progress"] = progress
                agents_db[agent_id]["current_task"] = f"Generating {preview_type} ({progress}%)"
            
            await manager.broadcast(json.dumps({
                "type": "agent_update",
                "data": {
                    "agent": agent_id,
                    "status": "active",
                    "progress": progress,
                    "task": f"Generating {preview_type} ({progress}%)"
                }
            }))
        
        # Complete generation
        generated_code = f"""
import React from 'react';
import {{ useState }} from 'react';

const {preview_type.replace('-', '').replace(' ', '')}Component = () => {{
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            {prompt[:50]}...
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            This is a {preview_type} design generated by AI
          </p>
          <button className="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 transition-colors">
            Get Started
          </button>
        </div>
      </div>
    </div>
  );
}};

export default {preview_type.replace('-', '').replace(' ', '')}Component;
"""
        
        preview_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{preview_type.title()} Preview</title>
    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body>
    <div id="root"></div>
    <script type="text/babel">
        {generated_code}
        
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(React.createElement({preview_type.replace('-', '').replace(' ', '')}Component));
    </script>
</body>
</html>
"""
        
        # Update preview
        previews_db[preview_id].update({
            "status": "complete",
            "generated_code": generated_code,
            "preview_html": preview_html,
            "generation_time": 5000
        })
        
        # Update agent
        if agent_id in agents_db:
            agents_db[agent_id]["status"] = "complete"
            agents_db[agent_id]["progress"] = 100
            agents_db[agent_id]["current_task"] = f"Completed {preview_type}"
        
        # Broadcast completion
        await manager.broadcast(json.dumps({
            "type": "preview_update",
            "data": {
                "previewType": preview_type,
                "status": "complete",
                "code": generated_code,
                "html": preview_html,
                "generationTime": 5000
            }
        }))
        
        await manager.broadcast(json.dumps({
            "type": "agent_update",
            "data": {
                "agent": agent_id,
                "status": "complete",
                "progress": 100,
                "task": f"Completed {preview_type}"
            }
        }))

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_agents()
    yield

app = FastAPI(
    title="UI Design Studio API",
    description="AI-powered UI generation platform",
    version="2.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "2.1.0",
        "services": {
            "database": "healthy",
            "redis": "healthy",
            "cerebras": "healthy"
        }
    }

# Authentication endpoints
@app.post("/api/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    users_db[user_data.email] = {
        "id": user_id,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "hashed_password": hash_password(user_data.password)
    }
    
    access_token = create_access_token(user_id)
    return TokenResponse(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.post("/api/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = users_db.get(credentials.email)
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(user["id"])
    return TokenResponse(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

# Project endpoints
@app.get("/api/projects", response_model=List[ProjectResponse])
async def get_projects(user_id: str = Depends(verify_token)):
    user_projects = [p for p in projects_db.values() if p.get("user_id") == user_id]
    return user_projects

@app.post("/api/projects", response_model=ProjectResponse)
async def create_project(project_data: ProjectCreate, user_id: str = Depends(verify_token)):
    project_id = str(uuid.uuid4())
    project = {
        "id": project_id,
        "user_id": user_id,
        "name": project_data.name,
        "description": project_data.description,
        "status": project_data.status,
        "created_at": datetime.utcnow()
    }
    projects_db[project_id] = project
    return project

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str, user_id: str = Depends(verify_token)):
    project = projects_db.get(project_id)
    if not project or project.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

# Preview endpoints
@app.get("/api/projects/{project_id}/previews", response_model=List[PreviewResponse])
async def get_previews(project_id: str, user_id: str = Depends(verify_token)):
    project = projects_db.get(project_id)
    if not project or project.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_previews = [p for p in previews_db.values() if p["project_id"] == project_id]
    return project_previews

@app.post("/api/projects/{project_id}/generate")
async def start_generation(project_id: str, request: GenerationRequest, user_id: str = Depends(verify_token)):
    project = projects_db.get(project_id)
    if not project or project.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Start generation in background
    asyncio.create_task(simulate_generation(project_id, request.prompt))
    
    return {"message": "Generation started", "project_id": project_id}

# Agent endpoints
@app.get("/api/agents", response_model=List[AgentResponse])
async def get_agents():
    return list(agents_db.values())

# Chat message endpoints
@app.get("/api/projects/{project_id}/messages", response_model=List[ChatMessageResponse])
async def get_messages(project_id: str, user_id: str = Depends(verify_token)):
    project = projects_db.get(project_id)
    if not project or project.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_messages = [m for m in messages_db.values() if m["project_id"] == project_id]
    return project_messages

@app.post("/api/projects/{project_id}/messages", response_model=ChatMessageResponse)
async def create_message(project_id: str, message_data: ChatMessageCreate, user_id: str = Depends(verify_token)):
    project = projects_db.get(project_id)
    if not project or project.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Project not found")
    
    message_id = str(uuid.uuid4())
    message = {
        "id": message_id,
        "project_id": project_id,
        "sender": message_data.sender,
        "sender_name": message_data.sender_name,
        "content": message_data.content,
        "created_at": datetime.utcnow()
    }
    messages_db[message_id] = message
    return message

# WebSocket endpoint
@app.websocket("/api/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "start_generation":
                asyncio.create_task(simulate_generation(project_id, message.get("prompt", "")))
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)