# UI Design Studio - Project Structure

## 📁 Clean Repository Structure

```
ui-design-studio/
├── 📁 backend/                    # FastAPI Backend
│   ├── 📁 database/               # Database connection & queries
│   │   └── connection.py
│   ├── 📁 models/                 # Pydantic schemas
│   │   └── schemas.py
│   ├── 📁 services/               # Core services
│   │   ├── auth_manager.py        # Authentication & JWT
│   │   ├── cerebras-client.py     # Cerebras AI integration
│   │   ├── crewai-orchestrator.py # Multi-agent orchestration
│   │   ├── monitoring.py          # Metrics & health monitoring
│   │   ├── rate_limiter.py        # Advanced rate limiting
│   │   └── websocket_manager.py   # Real-time communication
│   ├── 📁 tests/                  # Test suite
│   │   └── test_main.py
│   ├── .env.example              # Environment variables template
│   ├── Dockerfile                # Backend container
│   ├── main.py                   # FastAPI application
│   └── requirements.txt          # Python dependencies
│
├── 📁 client/                     # React Frontend
│   ├── 📁 src/
│   │   ├── 📁 components/         # React components
│   │   │   ├── 📁 ui/            # UI component library
│   │   │   ├── agent-status-card.tsx
│   │   │   ├── agent-status-panel.tsx
│   │   │   ├── chat-interface.tsx
│   │   │   ├── multi-preview-panel.tsx
│   │   │   ├── preview-window.tsx
│   │   │   └── real-time-collaboration.tsx
│   │   ├── 📁 hooks/             # Custom React hooks
│   │   │   ├── use-mobile.tsx
│   │   │   ├── use-toast.ts
│   │   │   ├── use-websocket.tsx
│   │   │   └── use-websocket-enhanced.tsx
│   │   ├── 📁 lib/               # Utility functions
│   │   │   ├── cerebras-api.ts
│   │   │   ├── queryClient.ts
│   │   │   ├── utils.ts
│   │   │   └── websocket.ts
│   │   ├── 📁 pages/             # Page components
│   │   │   ├── home.tsx
│   │   │   └── not-found.tsx
│   │   ├── 📁 store/             # State management
│   │   │   └── index.ts
│   │   ├── 📁 types/             # TypeScript types
│   │   │   └── websocket.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── .env.example              # Environment variables template
│   ├── components.json           # shadcn/ui configuration
│   ├── Dockerfile                # Frontend container
│   ├── index.html
│   ├── package.json              # Frontend dependencies
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── vite.config.ts
│
├── 📁 database/                  # Database initialization
│   └── init.sql
│
├── 📁 docs/                      # Documentation
│   └── API_REFERENCE.md
│
├── 📁 monitoring/                # Monitoring configuration
│   └── prometheus.yml
│
├── 📁 nginx/                     # Reverse proxy configuration
│   └── nginx.conf
│
├── .gitignore                    # Git ignore rules
├── docker-compose.yml            # Multi-service deployment
├── package.json                  # Workspace management
├── package-lock.json
├── pyproject.toml                # Python project configuration
└── README.md                     # Project documentation
```

## 🧹 **Cleanup Summary**

### ✅ **Removed Files**
- Duplicate configuration files (`App 2.tsx`, `package 2.json`, etc.)
- Old server directory (replaced with backend)
- Shared directory (proper separation achieved)
- Root-level config files (moved to appropriate directories)
- Unnecessary build artifacts and temporary files

### ✅ **Organized Structure**
- **Backend**: FastAPI application with proper service separation
- **Frontend**: React application with clean component organization
- **Database**: Centralized database initialization scripts
- **Monitoring**: Prometheus and Grafana configuration
- **Nginx**: Reverse proxy and load balancing configuration
- **Documentation**: Comprehensive API and project documentation

### ✅ **Key Improvements**
1. **Clear Separation**: Backend and frontend are completely separated
2. **Proper Configuration**: Each service has its own configuration files
3. **Clean Dependencies**: No duplicate or conflicting dependencies
4. **Workspace Management**: Root package.json manages the entire workspace
5. **Environment Templates**: Proper .env.example files for both services
6. **Docker Ready**: Complete Docker setup with multi-service architecture
7. **Monitoring Ready**: Full monitoring stack configuration included

## 🚀 **Quick Start Commands**

```bash
# Install all dependencies
npm run setup

# Start development servers
npm run dev

# Build for production
npm run build

# Run tests
npm run test

# Start with Docker
npm run docker:up
```

## 📋 **Next Steps**

1. **Environment Setup**: Copy `.env.example` files and configure your environment variables
2. **Database Setup**: Run the database initialization script
3. **Development**: Start the development servers with `npm run dev`
4. **Production**: Deploy using Docker Compose with `npm run docker:up`

The repository is now clean, organized, and ready for development and production deployment! 🎉
