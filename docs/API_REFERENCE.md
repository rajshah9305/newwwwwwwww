# API Reference

## Base URL
```
Development: http://localhost:8000
Production: https://api.yourdomain.com
```

## Authentication

All API endpoints (except public ones) require authentication via JWT Bearer token.

```http
Authorization: Bearer <your_jwt_token>
```

## Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "secure_password",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Login User
```http
POST /api/auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Refresh Token
```http
POST /api/auth/refresh
```

**Request Body:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Projects

#### Get All Projects
```http
GET /api/projects
```

**Response:**
```json
[
  {
    "id": "project-uuid",
    "name": "My Project",
    "description": "Project description",
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Create Project
```http
POST /api/projects
```

**Request Body:**
```json
{
  "name": "New Project",
  "description": "Project description",
  "status": "active"
}
```

#### Get Project by ID
```http
GET /api/projects/{project_id}
```

#### Update Project
```http
PUT /api/projects/{project_id}
```

#### Delete Project
```http
DELETE /api/projects/{project_id}
```

### Previews

#### Get Project Previews
```http
GET /api/projects/{project_id}/previews
```

**Response:**
```json
[
  {
    "id": "preview-uuid",
    "project_id": "project-uuid",
    "name": "Hero Focused",
    "type": "hero-focused",
    "status": "complete",
    "generated_code": "// React component code",
    "preview_html": "<html>...</html>",
    "generation_time": 5000,
    "metadata": {},
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Start Generation
```http
POST /api/projects/{project_id}/generate
```

**Request Body:**
```json
{
  "prompt": "Create a modern landing page for a SaaS product",
  "preview_types": ["hero-focused", "feature-grid", "social-proof", "minimalist"],
  "settings": {
    "theme": "dark",
    "style": "modern"
  }
}
```

**Response:**
```json
{
  "message": "Generation started",
  "project_id": "project-uuid"
}
```

#### Export Preview
```http
GET /api/previews/{preview_id}/export
```

**Query Parameters:**
- `format`: zip, tar, individual (default: zip)
- `include_assets`: true, false (default: true)
- `include_documentation`: true, false (default: true)

### Agents

#### Get All Agents
```http
GET /api/agents
```

**Response:**
```json
[
  {
    "id": "agent-uuid",
    "name": "architect",
    "role": "UI/UX Architect",
    "status": "active",
    "progress": 75,
    "current_task": "Designing component hierarchy",
    "metadata": {},
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### Chat Messages

#### Get Project Messages
```http
GET /api/projects/{project_id}/messages
```

#### Create Message
```http
POST /api/projects/{project_id}/messages
```

**Request Body:**
```json
{
  "sender": "user",
  "sender_name": "John Doe",
  "content": "Hello, can you generate a landing page?",
  "metadata": {}
}
```

### Health & Monitoring

#### Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "2.1.0",
  "services": {
    "database": "healthy",
    "redis": "healthy",
    "cerebras": "healthy"
  }
}
```

#### Get Metrics
```http
GET /api/metrics
```

**Response:**
```json
{
  "system": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "disk_usage": 23.1,
    "network_io": {
      "bytes_sent": 1024000,
      "bytes_recv": 2048000
    },
    "active_connections": 15,
    "timestamp": "2024-01-01T00:00:00Z"
  },
  "application": {
    "total_requests": 1250,
    "requests_per_minute": 45.2,
    "average_response_time": 0.234,
    "error_rate": 0.8,
    "active_users": 12,
    "generations_in_progress": 3,
    "timestamp": "2024-01-01T00:00:00Z"
  },
  "uptime_seconds": 86400,
  "total_metrics_collected": 50000
}
```

## WebSocket API

### Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/api/ws/{project_id}');
```

### Message Types

#### Agent Update
```json
{
  "type": "agent_update",
  "data": {
    "agent": "architect",
    "status": "active",
    "progress": 50,
    "task": "Analyzing requirements"
  },
  "timestamp": 1640995200000
}
```

#### Preview Update
```json
{
  "type": "preview_update",
  "data": {
    "previewType": "hero-focused",
    "status": "complete",
    "code": "// Generated React component",
    "html": "<html>...</html>",
    "generationTime": 5000
  },
  "timestamp": 1640995200000
}
```

#### Generation Started
```json
{
  "type": "generation_started",
  "data": {
    "project_id": "project-uuid",
    "prompt": "Create a modern landing page"
  },
  "timestamp": 1640995200000
}
```

#### Generation Complete
```json
{
  "type": "generation_complete",
  "data": {
    "project_id": "project-uuid",
    "results": [
      {
        "preview_type": "hero-focused",
        "status": "complete",
        "generation_time": 5000
      }
    ]
  },
  "timestamp": 1640995200000
}
```

#### System Message
```json
{
  "type": "system_message",
  "data": {
    "message": "Generation completed successfully",
    "level": "info"
  },
  "timestamp": 1640995200000
}
```

#### Error Message
```json
{
  "type": "error",
  "data": {
    "error": "Generation failed",
    "details": "AI service unavailable"
  },
  "timestamp": 1640995200000
}
```

### Sending Messages

#### Start Generation
```json
{
  "type": "start_generation",
  "data": {
    "prompt": "Create a modern landing page"
  }
}
```

#### Join Collaboration
```json
{
  "type": "join_collaboration",
  "data": {
    "userId": "user-uuid",
    "name": "John Doe",
    "timestamp": 1640995200000
  }
}
```

## Error Handling

### Error Response Format
```json
{
  "error": "Error type",
  "detail": "Detailed error message",
  "timestamp": "2024-01-01T00:00:00Z",
  "request_id": "req-uuid"
}
```

### HTTP Status Codes
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `429` - Rate Limit Exceeded
- `500` - Internal Server Error

### Rate Limiting
- Default: 60 requests per minute per IP
- Burst limit: 10 requests per minute
- Headers included in response:
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`

## SDKs and Libraries

### JavaScript/TypeScript
```bash
npm install @ui-studio/sdk
```

```javascript
import { UISStudioClient } from '@ui-studio/sdk';

const client = new UISStudioClient({
  apiUrl: 'http://localhost:8000',
  apiKey: 'your-api-key'
});

// Generate UI
const result = await client.generateUI({
  projectId: 'project-uuid',
  prompt: 'Create a modern landing page'
});
```

### Python
```bash
pip install ui-studio-sdk
```

```python
from ui_studio import UISStudioClient

client = UISStudioClient(
    api_url='http://localhost:8000',
    api_key='your-api-key'
)

# Generate UI
result = client.generate_ui(
    project_id='project-uuid',
    prompt='Create a modern landing page'
)
```

## Examples

### Complete Generation Workflow

1. **Create Project**
```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Landing Page", "description": "A modern landing page"}'
```

2. **Start Generation**
```bash
curl -X POST http://localhost:8000/api/projects/project-uuid/generate \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Create a modern SaaS landing page with hero section, features, and pricing"}'
```

3. **Monitor Progress via WebSocket**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/ws/project-uuid');
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  if (message.type === 'preview_update') {
    console.log('Preview updated:', message.data);
  }
};
```

4. **Get Generated Previews**
```bash
curl -X GET http://localhost:8000/api/projects/project-uuid/previews \
  -H "Authorization: Bearer your-token"
```

5. **Export Preview**
```bash
curl -X GET http://localhost:8000/api/previews/preview-uuid/export \
  -H "Authorization: Bearer your-token" \
  -o preview-export.zip
```
