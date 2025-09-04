"""
Database Connection Manager
Handles database connections, queries, and data persistence
"""

import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncpg
from asyncpg import Pool, Connection
import structlog

logger = structlog.get_logger()

class DatabaseManager:
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: Optional[Pool] = None
        
    async def initialize(self):
        """Initialize database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            logger.info("Database connection pool initialized")
            
            # Create tables if they don't exist
            await self._create_tables()
            
        except Exception as e:
            logger.error("Failed to initialize database", error=str(e))
            raise
    
    async def close(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")
    
    async def is_healthy(self) -> bool:
        """Check if database is healthy"""
        try:
            if not self.pool:
                return False
            
            async with self.pool.acquire() as conn:
                await conn.execute("SELECT 1")
            return True
        except Exception:
            return False
    
    async def _create_tables(self):
        """Create database tables if they don't exist"""
        async with self.pool.acquire() as conn:
            # Users table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    email VARCHAR(255) UNIQUE NOT NULL,
                    full_name VARCHAR(255) NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Projects table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
                    name VARCHAR(255) NOT NULL,
                    description TEXT,
                    status VARCHAR(50) DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Agents table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS agents (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    name VARCHAR(255) NOT NULL,
                    role VARCHAR(255) NOT NULL,
                    status VARCHAR(50) DEFAULT 'idle',
                    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
                    current_task TEXT,
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Previews table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS previews (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
                    name VARCHAR(255) NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    status VARCHAR(50) DEFAULT 'queued',
                    generated_code TEXT,
                    preview_html TEXT,
                    generation_time INTEGER,
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Chat messages table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
                    sender VARCHAR(50) NOT NULL,
                    sender_name VARCHAR(255),
                    content TEXT NOT NULL,
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Create indexes
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects(user_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_previews_project_id ON previews(project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_messages_project_id ON chat_messages(project_id)")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status)")
            
            logger.info("Database tables created/verified")
    
    # User operations
    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO users (email, full_name, hashed_password)
                VALUES ($1, $2, $3)
                RETURNING id, email, full_name, is_active, created_at
            """, user_data["email"], user_data["full_name"], user_data["hashed_password"])
            
            return dict(row)
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, email, full_name, hashed_password, is_active, created_at
                FROM users WHERE email = $1
            """, email)
            
            return dict(row) if row else None
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, email, full_name, is_active, created_at
                FROM users WHERE id = $1
            """, user_id)
            
            return dict(row) if row else None
    
    # Project operations
    async def create_project(self, project_data: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Create a new project"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO projects (user_id, name, description, status)
                VALUES ($1, $2, $3, $4)
                RETURNING id, name, description, status, created_at, updated_at
            """, user_id, project_data["name"], project_data.get("description"), project_data.get("status", "active"))
            
            return dict(row)
    
    async def get_user_projects(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all projects for a user"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, name, description, status, created_at, updated_at
                FROM projects WHERE user_id = $1
                ORDER BY created_at DESC
            """, user_id)
            
            return [dict(row) for row in rows]
    
    async def get_project(self, project_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific project"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT id, name, description, status, created_at, updated_at
                FROM projects WHERE id = $1 AND user_id = $2
            """, project_id, user_id)
            
            return dict(row) if row else None
    
    # Preview operations
    async def create_preview(self, preview_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new preview"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO previews (project_id, name, type, status, generated_code, preview_html, generation_time, metadata)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                RETURNING id, project_id, name, type, status, generated_code, preview_html, generation_time, metadata, created_at
            """, preview_data["project_id"], preview_data["name"], preview_data["type"], 
                 preview_data.get("status", "queued"), preview_data.get("generated_code"), 
                 preview_data.get("preview_html"), preview_data.get("generation_time"), 
                 preview_data.get("metadata"))
            
            return dict(row)
    
    async def get_project_previews(self, project_id: str) -> List[Dict[str, Any]]:
        """Get all previews for a project"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, project_id, name, type, status, generated_code, preview_html, generation_time, metadata, created_at
                FROM previews WHERE project_id = $1
                ORDER BY created_at ASC
            """, project_id)
            
            return [dict(row) for row in rows]
    
    async def update_preview(self, preview_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a preview"""
        async with self.pool.acquire() as conn:
            # Build dynamic update query
            set_clauses = []
            values = []
            param_count = 1
            
            for key, value in update_data.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${param_count}")
                    values.append(value)
                    param_count += 1
            
            if not set_clauses:
                return None
            
            values.append(preview_id)
            query = f"""
                UPDATE previews 
                SET {', '.join(set_clauses)}, updated_at = NOW()
                WHERE id = ${param_count}
                RETURNING id, project_id, name, type, status, generated_code, preview_html, generation_time, metadata, created_at
            """
            
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    # Agent operations
    async def get_agents(self) -> List[Dict[str, Any]]:
        """Get all agents"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, name, role, status, progress, current_task, metadata, created_at
                FROM agents
                ORDER BY created_at ASC
            """)
            
            return [dict(row) for row in rows]
    
    async def create_agent(self, agent_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new agent"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO agents (name, role, status, progress, current_task, metadata)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id, name, role, status, progress, current_task, metadata, created_at
            """, agent_data["name"], agent_data["role"], agent_data.get("status", "idle"),
                 agent_data.get("progress", 0), agent_data.get("current_task"), agent_data.get("metadata"))
            
            return dict(row)
    
    async def update_agent(self, agent_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an agent"""
        async with self.pool.acquire() as conn:
            # Build dynamic update query
            set_clauses = []
            values = []
            param_count = 1
            
            for key, value in update_data.items():
                if value is not None:
                    set_clauses.append(f"{key} = ${param_count}")
                    values.append(value)
                    param_count += 1
            
            if not set_clauses:
                return None
            
            values.append(agent_id)
            query = f"""
                UPDATE agents 
                SET {', '.join(set_clauses)}
                WHERE id = ${param_count}
                RETURNING id, name, role, status, progress, current_task, metadata, created_at
            """
            
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    # Chat message operations
    async def create_chat_message(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new chat message"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                INSERT INTO chat_messages (project_id, sender, sender_name, content, metadata)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING id, project_id, sender, sender_name, content, metadata, created_at
            """, message_data["project_id"], message_data["sender"], message_data.get("sender_name"),
                 message_data["content"], message_data.get("metadata"))
            
            return dict(row)
    
    async def get_project_messages(self, project_id: str) -> List[Dict[str, Any]]:
        """Get all chat messages for a project"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, project_id, sender, sender_name, content, metadata, created_at
                FROM chat_messages WHERE project_id = $1
                ORDER BY created_at ASC
            """, project_id)
            
            return [dict(row) for row in rows]
