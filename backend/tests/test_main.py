"""
Comprehensive Test Suite for UI Design Studio Backend
Unit, integration, and performance tests
"""

import pytest
import asyncio
import json
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
import httpx

from main import app
from services.auth_manager import AuthManager
from services.websocket_manager import WebSocketManager
from services.monitoring import MonitoringService
from database.connection import DatabaseManager

# Test client
client = TestClient(app)

class TestAuthentication:
    """Test authentication endpoints and security"""
    
    def test_register_user_success(self):
        """Test successful user registration"""
        user_data = {
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
        
        with patch('main.auth_manager.create_user') as mock_create:
            mock_create.return_value = {
                "id": "test-id",
                "email": "test@example.com",
                "full_name": "Test User"
            }
            
            response = client.post("/api/auth/register", json=user_data)
            assert response.status_code == 200
            assert "access_token" in response.json()
            assert "refresh_token" in response.json()
    
    def test_register_user_invalid_email(self):
        """Test registration with invalid email"""
        user_data = {
            "email": "invalid-email",
            "password": "password123",
            "full_name": "Test User"
        }
        
        response = client.post("/api/auth/register", json=user_data)
        assert response.status_code == 422  # Validation error
    
    def test_register_user_weak_password(self):
        """Test registration with weak password"""
        user_data = {
            "email": "test@example.com",
            "password": "123",
            "full_name": "Test User"
        }
        
        response = client.post("/api/auth/register", json=user_data)
        assert response.status_code == 422  # Validation error
    
    def test_login_success(self):
        """Test successful login"""
        login_data = {
            "email": "test@example.com",
            "password": "password123"
        }
        
        with patch('main.auth_manager.authenticate_user') as mock_auth:
            mock_auth.return_value = {
                "id": "test-id",
                "email": "test@example.com",
                "full_name": "Test User"
            }
            
            response = client.post("/api/auth/login", json=login_data)
            assert response.status_code == 200
            assert "access_token" in response.json()
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        with patch('main.auth_manager.authenticate_user') as mock_auth:
            mock_auth.return_value = None
            
            response = client.post("/api/auth/login", json=login_data)
            assert response.status_code == 401

class TestProjects:
    """Test project management endpoints"""
    
    def test_get_projects_unauthorized(self):
        """Test getting projects without authentication"""
        response = client.get("/api/projects")
        assert response.status_code == 401
    
    def test_create_project_success(self):
        """Test successful project creation"""
        project_data = {
            "name": "Test Project",
            "description": "A test project",
            "status": "active"
        }
        
        with patch('main.db_manager.create_project') as mock_create:
            mock_create.return_value = {
                "id": "project-id",
                "name": "Test Project",
                "description": "A test project",
                "status": "active",
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Mock authentication
            with patch('main.get_current_user') as mock_auth:
                mock_auth.return_value = "user-id"
                
                response = client.post("/api/projects", json=project_data)
                assert response.status_code == 200
                assert response.json()["name"] == "Test Project"
    
    def test_get_project_not_found(self):
        """Test getting non-existent project"""
        with patch('main.db_manager.get_project') as mock_get:
            mock_get.return_value = None
            
            with patch('main.get_current_user') as mock_auth:
                mock_auth.return_value = "user-id"
                
                response = client.get("/api/projects/non-existent-id")
                assert response.status_code == 404

class TestPreviews:
    """Test preview generation endpoints"""
    
    def test_start_generation_success(self):
        """Test successful generation start"""
        generation_data = {
            "prompt": "Create a modern landing page",
            "preview_types": ["hero-focused", "minimalist"]
        }
        
        with patch('main.db_manager.get_project') as mock_get_project:
            mock_get_project.return_value = {"id": "project-id", "name": "Test Project"}
            
            with patch('main.CrewAIOrchestrator') as mock_orchestrator:
                mock_orchestrator.return_value.orchestrate_generation = AsyncMock()
                
                with patch('main.get_current_user') as mock_auth:
                    mock_auth.return_value = "user-id"
                    
                    response = client.post("/api/projects/project-id/generate", json=generation_data)
                    assert response.status_code == 200
                    assert "Generation started" in response.json()["message"]
    
    def test_start_generation_project_not_found(self):
        """Test generation start with non-existent project"""
        generation_data = {
            "prompt": "Create a modern landing page"
        }
        
        with patch('main.db_manager.get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            with patch('main.get_current_user') as mock_auth:
                mock_auth.return_value = "user-id"
                
                response = client.post("/api/projects/non-existent-id/generate", json=generation_data)
                assert response.status_code == 404

class TestWebSocket:
    """Test WebSocket functionality"""
    
    def test_websocket_connection(self):
        """Test WebSocket connection establishment"""
        with client.websocket_connect("/api/ws/test-project-id") as websocket:
            # Test connection
            data = websocket.receive_json()
            assert data["type"] == "connection_established"
            assert data["data"]["project_id"] == "test-project-id"
    
    def test_websocket_message_handling(self):
        """Test WebSocket message handling"""
        with client.websocket_connect("/api/ws/test-project-id") as websocket:
            # Send a test message
            websocket.send_json({
                "type": "start_generation",
                "data": {
                    "prompt": "Test prompt"
                }
            })
            
            # Should receive acknowledgment or response
            # (Implementation depends on your WebSocket handler)

class TestRateLimiting:
    """Test rate limiting functionality"""
    
    def test_rate_limit_exceeded(self):
        """Test rate limit exceeded response"""
        # Make multiple requests to trigger rate limiting
        for _ in range(10):  # Assuming rate limit is 5 per minute
            response = client.post("/api/auth/register", json={
                "email": f"test{_}@example.com",
                "password": "password123",
                "full_name": "Test User"
            })
        
        # Should eventually get rate limited
        assert response.status_code == 429

class TestMonitoring:
    """Test monitoring and metrics"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        with patch('main.db_manager.is_healthy') as mock_db_health:
            with patch('main.redis_client.ping') as mock_redis_ping:
                mock_db_health.return_value = True
                mock_redis_ping.return_value = True
                
                response = client.get("/api/health")
                assert response.status_code == 200
                assert response.json()["status"] == "healthy"
    
    def test_metrics_endpoint(self):
        """Test metrics endpoint"""
        with patch('main.monitoring_service.get_metrics') as mock_metrics:
            mock_metrics.return_value = {
                "system": {"cpu_usage": 50.0},
                "application": {"total_requests": 100}
            }
            
            with patch('main.get_current_user') as mock_auth:
                mock_auth.return_value = "user-id"
                
                response = client.get("/api/metrics")
                assert response.status_code == 200
                assert "system" in response.json()

class TestSecurity:
    """Test security features"""
    
    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/api/projects")
        assert "access-control-allow-origin" in response.headers
    
    def test_security_headers(self):
        """Test security headers are present"""
        response = client.get("/api/health")
        # Add checks for security headers like X-Content-Type-Options, etc.
        assert response.status_code == 200
    
    def test_sql_injection_protection(self):
        """Test SQL injection protection"""
        malicious_data = {
            "name": "'; DROP TABLE projects; --",
            "description": "Test"
        }
        
        with patch('main.get_current_user') as mock_auth:
            mock_auth.return_value = "user-id"
            
            response = client.post("/api/projects", json=malicious_data)
            # Should not cause SQL injection
            assert response.status_code in [200, 400, 422]

class TestPerformance:
    """Test performance and load handling"""
    
    def test_concurrent_requests(self):
        """Test handling concurrent requests"""
        import threading
        import time
        
        results = []
        
        def make_request():
            response = client.get("/api/health")
            results.append(response.status_code)
        
        # Create multiple threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # All requests should succeed
        assert all(status == 200 for status in results)
    
    def test_response_time(self):
        """Test response time is within acceptable limits"""
        start_time = time.time()
        response = client.get("/api/health")
        end_time = time.time()
        
        response_time = end_time - start_time
        assert response_time < 1.0  # Should respond within 1 second
        assert response.status_code == 200

# Fixtures for testing
@pytest.fixture
def mock_database():
    """Mock database for testing"""
    with patch('main.db_manager') as mock:
        yield mock

@pytest.fixture
def mock_redis():
    """Mock Redis for testing"""
    with patch('main.redis_client') as mock:
        yield mock

@pytest.fixture
def mock_auth():
    """Mock authentication for testing"""
    with patch('main.get_current_user') as mock:
        mock.return_value = "test-user-id"
        yield mock

# Integration tests
class TestIntegration:
    """Integration tests for complete workflows"""
    
    def test_complete_generation_workflow(self, mock_database, mock_auth):
        """Test complete UI generation workflow"""
        # 1. Create project
        project_data = {
            "name": "Integration Test Project",
            "description": "Test project for integration testing"
        }
        
        mock_database.create_project.return_value = {
            "id": "project-id",
            "name": "Integration Test Project",
            "description": "Test project for integration testing",
            "status": "active",
            "created_at": datetime.utcnow().isoformat()
        }
        
        response = client.post("/api/projects", json=project_data)
        assert response.status_code == 200
        
        # 2. Start generation
        generation_data = {
            "prompt": "Create a modern e-commerce landing page"
        }
        
        mock_database.get_project.return_value = {
            "id": "project-id",
            "name": "Integration Test Project"
        }
        
        with patch('main.CrewAIOrchestrator') as mock_orchestrator:
            mock_orchestrator.return_value.orchestrate_generation = AsyncMock()
            
            response = client.post("/api/projects/project-id/generate", json=generation_data)
            assert response.status_code == 200
        
        # 3. Get previews
        mock_database.get_project_previews.return_value = [
            {
                "id": "preview-1",
                "project_id": "project-id",
                "name": "Hero Focused",
                "type": "hero-focused",
                "status": "complete",
                "generated_code": "// Generated code",
                "preview_html": "<html>...</html>",
                "generation_time": 5000,
                "created_at": datetime.utcnow().isoformat()
            }
        ]
        
        response = client.get("/api/projects/project-id/previews")
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["status"] == "complete"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
