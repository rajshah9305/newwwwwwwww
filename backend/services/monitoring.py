"""
Monitoring and Analytics Service
Handles metrics collection, performance monitoring, and system health
"""

import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()

@dataclass
class MetricPoint:
    """A single metric data point"""
    name: str
    value: float
    timestamp: datetime
    tags: Dict[str, str] = field(default_factory=dict)

@dataclass
class SystemMetrics:
    """System performance metrics"""
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_io: Dict[str, int]
    active_connections: int
    timestamp: datetime

@dataclass
class ApplicationMetrics:
    """Application-specific metrics"""
    total_requests: int
    requests_per_minute: float
    average_response_time: float
    error_rate: float
    active_users: int
    generations_in_progress: int
    timestamp: datetime

class MonitoringService:
    def __init__(self):
        self.metrics_history: List[MetricPoint] = []
        self.system_metrics: Optional[SystemMetrics] = None
        self.app_metrics: Optional[ApplicationMetrics] = None
        self.request_times: List[float] = []
        self.error_count = 0
        self.total_requests = 0
        self.start_time = time.time()
        
    async def initialize(self):
        """Initialize the monitoring service"""
        logger.info("Initializing monitoring service")
        # Start background tasks
        asyncio.create_task(self._collect_system_metrics())
        asyncio.create_task(self._cleanup_old_metrics())
    
    async def record_request(self, duration: float, status_code: int, endpoint: str):
        """Record a request metric"""
        self.total_requests += 1
        self.request_times.append(duration)
        
        if status_code >= 400:
            self.error_count += 1
        
        # Keep only last 1000 request times for rolling average
        if len(self.request_times) > 1000:
            self.request_times = self.request_times[-1000:]
        
        # Record metric
        await self._record_metric("request_duration", duration, {
            "endpoint": endpoint,
            "status_code": str(status_code)
        })
    
    async def record_generation_start(self, project_id: str, preview_type: str):
        """Record that a generation has started"""
        await self._record_metric("generation_started", 1, {
            "project_id": project_id,
            "preview_type": preview_type
        })
    
    async def record_generation_complete(self, project_id: str, preview_type: str, duration: float):
        """Record that a generation has completed"""
        await self._record_metric("generation_completed", 1, {
            "project_id": project_id,
            "preview_type": preview_type
        })
        await self._record_metric("generation_duration", duration, {
            "project_id": project_id,
            "preview_type": preview_type
        })
    
    async def record_error(self, error_type: str, error_message: str, context: Dict[str, Any] = None):
        """Record an error occurrence"""
        await self._record_metric("error_occurred", 1, {
            "error_type": error_type,
            "error_message": error_message,
            **context or {}
        })
        logger.error("Error recorded", error_type=error_type, error_message=error_message)
    
    async def record_user_action(self, user_id: str, action: str, metadata: Dict[str, Any] = None):
        """Record a user action"""
        await self._record_metric("user_action", 1, {
            "user_id": user_id,
            "action": action,
            **metadata or {}
        })
    
    async def _record_metric(self, name: str, value: float, tags: Dict[str, str] = None):
        """Record a metric data point"""
        metric = MetricPoint(
            name=name,
            value=value,
            timestamp=datetime.utcnow(),
            tags=tags or {}
        )
        self.metrics_history.append(metric)
    
    async def _collect_system_metrics(self):
        """Collect system metrics periodically"""
        while True:
            try:
                # In a real implementation, you would collect actual system metrics
                # For now, we'll simulate some metrics
                import psutil
                
                self.system_metrics = SystemMetrics(
                    cpu_usage=psutil.cpu_percent(),
                    memory_usage=psutil.virtual_memory().percent,
                    disk_usage=psutil.disk_usage('/').percent,
                    network_io={
                        "bytes_sent": psutil.net_io_counters().bytes_sent,
                        "bytes_recv": psutil.net_io_counters().bytes_recv
                    },
                    active_connections=0,  # Would be populated from WebSocket manager
                    timestamp=datetime.utcnow()
                )
                
                # Update application metrics
                self.app_metrics = ApplicationMetrics(
                    total_requests=self.total_requests,
                    requests_per_minute=self._calculate_rpm(),
                    average_response_time=self._calculate_avg_response_time(),
                    error_rate=self._calculate_error_rate(),
                    active_users=0,  # Would be populated from auth manager
                    generations_in_progress=0,  # Would be populated from orchestrator
                    timestamp=datetime.utcnow()
                )
                
            except Exception as e:
                logger.error("Failed to collect system metrics", error=str(e))
            
            await asyncio.sleep(30)  # Collect every 30 seconds
    
    async def _cleanup_old_metrics(self):
        """Clean up old metrics to prevent memory bloat"""
        while True:
            try:
                cutoff_time = datetime.utcnow() - timedelta(hours=24)
                self.metrics_history = [
                    m for m in self.metrics_history 
                    if m.timestamp > cutoff_time
                ]
            except Exception as e:
                logger.error("Failed to cleanup old metrics", error=str(e))
            
            await asyncio.sleep(3600)  # Cleanup every hour
    
    def _calculate_rpm(self) -> float:
        """Calculate requests per minute"""
        if not self.request_times:
            return 0.0
        
        # Count requests in last minute
        one_minute_ago = time.time() - 60
        recent_requests = len([t for t in self.request_times if t > one_minute_ago])
        return recent_requests
    
    def _calculate_avg_response_time(self) -> float:
        """Calculate average response time"""
        if not self.request_times:
            return 0.0
        
        return sum(self.request_times) / len(self.request_times)
    
    def _calculate_error_rate(self) -> float:
        """Calculate error rate percentage"""
        if self.total_requests == 0:
            return 0.0
        
        return (self.error_count / self.total_requests) * 100
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics summary"""
        return {
            "system": self.system_metrics.__dict__ if self.system_metrics else None,
            "application": self.app_metrics.__dict__ if self.app_metrics else None,
            "uptime_seconds": time.time() - self.start_time,
            "total_metrics_collected": len(self.metrics_history)
        }
    
    async def get_metric_history(self, metric_name: str, hours: int = 1) -> List[Dict[str, Any]]:
        """Get historical data for a specific metric"""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        return [
            {
                "name": m.name,
                "value": m.value,
                "timestamp": m.timestamp.isoformat(),
                "tags": m.tags
            }
            for m in self.metrics_history
            if m.name == metric_name and m.timestamp > cutoff_time
        ]
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get overall system health status"""
        health_score = 100.0
        issues = []
        
        if self.system_metrics:
            if self.system_metrics.cpu_usage > 80:
                health_score -= 20
                issues.append("High CPU usage")
            
            if self.system_metrics.memory_usage > 90:
                health_score -= 30
                issues.append("High memory usage")
            
            if self.system_metrics.disk_usage > 95:
                health_score -= 25
                issues.append("High disk usage")
        
        if self.app_metrics:
            if self.app_metrics.error_rate > 5:
                health_score -= 15
                issues.append("High error rate")
            
            if self.app_metrics.average_response_time > 2.0:
                health_score -= 10
                issues.append("Slow response times")
        
        return {
            "health_score": max(0, health_score),
            "status": "healthy" if health_score > 80 else "degraded" if health_score > 50 else "unhealthy",
            "issues": issues,
            "timestamp": datetime.utcnow().isoformat()
        }

