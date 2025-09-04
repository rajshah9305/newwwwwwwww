# 🎨 UI Design Studio Platform

A production-ready, AI-powered UI design studio with real-time generation, modern web interface, and instant deployment capabilities. Built with FastAPI, React, TypeScript, and ready for Vercel deployment.

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/yourusername/ui-design-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?logo=fastapi)](https://fastapi.tiangolo.com/)

## 🚀 Features

### Core Capabilities
- **AI-Powered UI Generation**: Generate 4 concurrent UI previews using Cerebras AI and CrewAI orchestration
- **Real-time Collaboration**: Live cursors, presence indicators, and real-time updates
- **Advanced State Management**: Zustand-based state management with persistence
- **Multi-agent Orchestration**: 6 specialized AI agents for different aspects of UI generation
- **Live Preview System**: Real-time rendering of generated UI components
- **Responsive Design**: Mobile-first approach with adaptive layouts

### Security & Performance
- **Advanced Authentication**: JWT-based auth with refresh tokens
- **Rate Limiting**: Redis-backed rate limiting with multiple strategies
- **CORS Protection**: Comprehensive CORS and security headers
- **Monitoring**: Prometheus, Grafana, and structured logging
- **Health Checks**: Comprehensive health monitoring and alerting

### Development & Deployment
- **Docker Support**: Multi-stage Docker builds for production
- **CI/CD Ready**: GitHub Actions workflows for automated deployment
- **Comprehensive Testing**: Unit, integration, and E2E test suites
- **Monitoring Stack**: ELK stack for logging and Jaeger for tracing

## 🏗️ Architecture

### Backend (FastAPI)
```
backend/
├── main.py                 # FastAPI application entry point
├── models/
│   └── schemas.py          # Pydantic models and validation
├── services/
│   ├── auth_manager.py     # Authentication and JWT handling
│   ├── websocket_manager.py # Real-time communication
│   ├── monitoring.py       # Metrics and health monitoring
│   ├── rate_limiter.py     # Advanced rate limiting
│   └── cerebras_client.py  # Cerebras AI integration
├── database/
│   └── connection.py       # Database connection and queries
└── tests/
    └── test_main.py        # Comprehensive test suite
```

### Frontend (React + TypeScript)
```
client/
├── src/
│   ├── components/         # React components
│   ├── hooks/             # Custom React hooks
│   ├── store/             # Zustand state management
│   ├── types/             # TypeScript type definitions
│   └── lib/               # Utility functions
└── public/                # Static assets
```

### AI Integration
- **Cerebras AI**: High-performance inference for UI generation
- **CrewAI**: Multi-agent orchestration with specialized roles
- **6 AI Agents**: Architect, Style Curator, Code Generator, Previewer, QA Tester, Exporter

## ⚡ Quick Start

### 🚀 Deploy to Vercel (Recommended)

1. **Fork this repository**
2. **Deploy Backend:**
   - Go to [Vercel Dashboard](https://vercel.com/dashboard)
   - Import the `backend` folder
   - Set environment variables:
     - `SECRET_KEY`: Generate a secure random string
     - `CEREBRAS_API_KEY`: Your Cerebras API key (optional)
   - Deploy

3. **Deploy Frontend:**
   - Create another Vercel project
   - Import the `client` folder
   - Set environment variable:
     - `VITE_API_URL`: Your backend URL
   - Deploy

4. **Update API URL:**
   - Copy your backend URL from Vercel
   - Update `client/vercel.json` with the correct API URL
   - Redeploy the frontend

### 🛠️ Local Development

**Prerequisites:**
- Node.js 18+
- Python 3.11+

**Setup:**
```bash
# Clone repository
git clone https://github.com/yourusername/ui-design-studio.git
cd ui-design-studio

# Install dependencies
npm install
cd client && npm install && cd ..
cd backend && pip install -r requirements.txt && cd ..

# Start development servers
npm run dev
```

**Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

### 🐳 Docker Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🔧 Configuration

### Database Setup
```sql
-- PostgreSQL database initialization
CREATE DATABASE ui_studio;
CREATE USER ui_studio_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE ui_studio TO ui_studio_user;
```

### Redis Configuration
```bash
# Redis configuration for rate limiting
redis-server --appendonly yes --requirepass your_redis_password
```

### Monitoring Setup
The platform includes comprehensive monitoring with:
- **Prometheus**: Metrics collection
- **Grafana**: Visualization dashboards
- **ELK Stack**: Log aggregation and analysis
- **Jaeger**: Distributed tracing

## 📚 API Documentation

### Authentication Endpoints
```http
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh
```

### Project Management
```http
GET    /api/projects
POST   /api/projects
GET    /api/projects/{id}
PUT    /api/projects/{id}
DELETE /api/projects/{id}
```

### UI Generation
```http
POST /api/projects/{id}/generate
GET  /api/projects/{id}/previews
GET  /api/previews/{id}/export
```

### Real-time WebSocket
```http
WS /api/ws/{project_id}
```

### WebSocket Message Types
- `agent_update`: Agent status updates
- `preview_update`: Preview generation progress
- `generation_started`: Generation process started
- `generation_complete`: Generation process completed
- `system_message`: System notifications
- `error`: Error messages

## 🧪 Testing

### Run Tests
```bash
# Backend tests
cd backend
pytest tests/ -v --cov=.

# Frontend tests
cd client
npm test

# E2E tests
npm run test:e2e
```

### Test Coverage
- Unit tests: 90%+ coverage
- Integration tests: Complete API workflow testing
- E2E tests: Full user journey testing
- Performance tests: Load and stress testing

## 🚀 Deployment

### Production Deployment

1. **Build and deploy with Docker**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

2. **Kubernetes deployment**
```bash
kubectl apply -f k8s/
```

3. **Environment-specific configurations**
- Development: `docker-compose.yml`
- Staging: `docker-compose.staging.yml`
- Production: `docker-compose.prod.yml`

### CI/CD Pipeline
The platform includes GitHub Actions workflows for:
- Automated testing
- Security scanning
- Docker image building
- Deployment to staging/production

## 🔒 Security

### Security Features
- JWT-based authentication with refresh tokens
- Rate limiting with Redis backend
- CORS protection
- Input validation and sanitization
- SQL injection prevention
- XSS protection
- CSRF protection

### Security Headers
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`

## 📊 Monitoring & Observability

### Metrics
- Request/response times
- Error rates
- System resource usage
- AI generation performance
- User activity metrics

### Logging
- Structured logging with JSON format
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Centralized logging with ELK stack
- Request tracing with correlation IDs

### Alerting
- Prometheus alerts for system health
- Grafana dashboards for visualization
- Sentry integration for error tracking
- Custom alerting rules for business metrics

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Standards
- TypeScript for frontend
- Python with type hints for backend
- Black for Python formatting
- Prettier for TypeScript formatting
- ESLint for code quality
- Conventional commits for commit messages

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- [API Documentation](http://localhost:8000/api/docs)
- [Component Library](http://localhost:3000/storybook)
- [Architecture Guide](docs/architecture.md)

### Getting Help
- GitHub Issues for bug reports
- GitHub Discussions for questions
- Discord community for real-time support

## 🗺️ Roadmap

### Upcoming Features
- [ ] Advanced AI model fine-tuning
- [ ] Custom component library
- [ ] Team collaboration features
- [ ] Version control for designs
- [ ] Advanced export options
- [ ] Plugin system
- [ ] Mobile app
- [ ] Desktop application

### Performance Improvements
- [ ] CDN integration
- [ ] Advanced caching strategies
- [ ] Database optimization
- [ ] AI model optimization
- [ ] Real-time performance monitoring

---

Built with ❤️ using FastAPI, React, TypeScript, and AI