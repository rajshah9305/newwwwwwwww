"""
Advanced Rate Limiting Service
Implements sophisticated rate limiting with Redis backend
"""

import time
import asyncio
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import structlog

logger = structlog.get_logger()

class RateLimitType(Enum):
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"

@dataclass
class RateLimitConfig:
    """Rate limit configuration"""
    requests_per_minute: int = 60
    burst_limit: int = 10
    window_size: int = 60  # seconds
    rate_limit_type: RateLimitType = RateLimitType.SLIDING_WINDOW
    block_duration: int = 300  # seconds to block after limit exceeded

@dataclass
class RateLimitResult:
    """Rate limit check result"""
    allowed: bool
    remaining: int
    reset_time: int
    retry_after: Optional[int] = None
    limit_exceeded: bool = False

class AdvancedRateLimiter:
    def __init__(self, redis_client=None):
        self.redis_client = redis_client
        self.local_cache: Dict[str, Dict] = {}
        self.cache_ttl = 60  # seconds
        
    async def check_rate_limit(
        self, 
        identifier: str, 
        config: RateLimitConfig,
        endpoint: str = "default"
    ) -> RateLimitResult:
        """Check if request is within rate limits"""
        
        if self.redis_client:
            return await self._check_redis_rate_limit(identifier, config, endpoint)
        else:
            return await self._check_local_rate_limit(identifier, config, endpoint)
    
    async def _check_redis_rate_limit(
        self, 
        identifier: str, 
        config: RateLimitConfig,
        endpoint: str
    ) -> RateLimitResult:
        """Check rate limit using Redis"""
        try:
            current_time = int(time.time())
            window_start = current_time - config.window_size
            
            # Create Redis keys
            key_prefix = f"rate_limit:{endpoint}:{identifier}"
            request_key = f"{key_prefix}:requests"
            block_key = f"{key_prefix}:blocked"
            
            # Check if currently blocked
            is_blocked = await self.redis_client.get(block_key)
            if is_blocked:
                retry_after = int(is_blocked) - current_time
                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    reset_time=int(is_blocked),
                    retry_after=max(0, retry_after),
                    limit_exceeded=True
                )
            
            # Use sliding window approach
            pipe = self.redis_client.pipeline()
            
            # Remove old requests outside the window
            pipe.zremrangebyscore(request_key, 0, window_start)
            
            # Count current requests in window
            pipe.zcard(request_key)
            
            # Add current request
            pipe.zadd(request_key, {str(current_time): current_time})
            
            # Set expiration
            pipe.expire(request_key, config.window_size)
            
            results = await pipe.execute()
            current_requests = results[1]
            
            # Check if limit exceeded
            if current_requests >= config.requests_per_minute:
                # Block the identifier
                block_until = current_time + config.block_duration
                await self.redis_client.setex(block_key, config.block_duration, block_until)
                
                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    reset_time=block_until,
                    retry_after=config.block_duration,
                    limit_exceeded=True
                )
            
            # Calculate remaining requests
            remaining = max(0, config.requests_per_minute - current_requests - 1)
            reset_time = current_time + config.window_size
            
            return RateLimitResult(
                allowed=True,
                remaining=remaining,
                reset_time=reset_time
            )
            
        except Exception as e:
            logger.error("Redis rate limit check failed", error=str(e))
            # Fallback to allowing the request
            return RateLimitResult(
                allowed=True,
                remaining=config.requests_per_minute - 1,
                reset_time=int(time.time()) + config.window_size
            )
    
    async def _check_local_rate_limit(
        self, 
        identifier: str, 
        config: RateLimitConfig,
        endpoint: str
    ) -> RateLimitResult:
        """Check rate limit using local cache (fallback)"""
        current_time = time.time()
        cache_key = f"{endpoint}:{identifier}"
        
        # Clean up old entries
        self._cleanup_local_cache(current_time)
        
        # Get or create entry for this identifier
        if cache_key not in self.local_cache:
            self.local_cache[cache_key] = {
                "requests": [],
                "blocked_until": 0
            }
        
        entry = self.local_cache[cache_key]
        
        # Check if currently blocked
        if entry["blocked_until"] > current_time:
            retry_after = int(entry["blocked_until"] - current_time)
            return RateLimitResult(
                allowed=False,
                remaining=0,
                reset_time=int(entry["blocked_until"]),
                retry_after=retry_after,
                limit_exceeded=True
            )
        
        # Remove old requests outside the window
        window_start = current_time - config.window_size
        entry["requests"] = [req_time for req_time in entry["requests"] if req_time > window_start]
        
        # Check if limit exceeded
        if len(entry["requests"]) >= config.requests_per_minute:
            # Block the identifier
            entry["blocked_until"] = current_time + config.block_duration
            
            return RateLimitResult(
                allowed=False,
                remaining=0,
                reset_time=int(entry["blocked_until"]),
                retry_after=config.block_duration,
                limit_exceeded=True
            )
        
        # Add current request
        entry["requests"].append(current_time)
        
        # Calculate remaining requests
        remaining = max(0, config.requests_per_minute - len(entry["requests"]))
        reset_time = int(current_time + config.window_size)
        
        return RateLimitResult(
            allowed=True,
            remaining=remaining,
            reset_time=reset_time
        )
    
    def _cleanup_local_cache(self, current_time: float):
        """Clean up old entries from local cache"""
        cutoff_time = current_time - self.cache_ttl
        
        keys_to_remove = []
        for key, entry in self.local_cache.items():
            if entry["blocked_until"] < cutoff_time and not entry["requests"]:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.local_cache[key]
    
    async def get_rate_limit_status(self, identifier: str, endpoint: str = "default") -> Dict:
        """Get current rate limit status for an identifier"""
        if self.redis_client:
            return await self._get_redis_status(identifier, endpoint)
        else:
            return self._get_local_status(identifier, endpoint)
    
    async def _get_redis_status(self, identifier: str, endpoint: str) -> Dict:
        """Get rate limit status from Redis"""
        try:
            current_time = int(time.time())
            key_prefix = f"rate_limit:{endpoint}:{identifier}"
            request_key = f"{key_prefix}:requests"
            block_key = f"{key_prefix}:blocked"
            
            # Get current request count
            request_count = await self.redis_client.zcard(request_key)
            
            # Check if blocked
            blocked_until = await self.redis_client.get(block_key)
            is_blocked = blocked_until and int(blocked_until) > current_time
            
            return {
                "identifier": identifier,
                "endpoint": endpoint,
                "request_count": request_count,
                "is_blocked": bool(is_blocked),
                "blocked_until": int(blocked_until) if blocked_until else None,
                "timestamp": current_time
            }
        except Exception as e:
            logger.error("Failed to get Redis rate limit status", error=str(e))
            return {"error": "Failed to get status"}
    
    def _get_local_status(self, identifier: str, endpoint: str) -> Dict:
        """Get rate limit status from local cache"""
        cache_key = f"{endpoint}:{identifier}"
        current_time = time.time()
        
        if cache_key not in self.local_cache:
            return {
                "identifier": identifier,
                "endpoint": endpoint,
                "request_count": 0,
                "is_blocked": False,
                "blocked_until": None,
                "timestamp": int(current_time)
            }
        
        entry = self.local_cache[cache_key]
        is_blocked = entry["blocked_until"] > current_time
        
        return {
            "identifier": identifier,
            "endpoint": endpoint,
            "request_count": len(entry["requests"]),
            "is_blocked": is_blocked,
            "blocked_until": int(entry["blocked_until"]) if is_blocked else None,
            "timestamp": int(current_time)
        }
    
    async def reset_rate_limit(self, identifier: str, endpoint: str = "default"):
        """Reset rate limit for an identifier"""
        if self.redis_client:
            await self._reset_redis_rate_limit(identifier, endpoint)
        else:
            self._reset_local_rate_limit(identifier, endpoint)
    
    async def _reset_redis_rate_limit(self, identifier: str, endpoint: str):
        """Reset rate limit in Redis"""
        try:
            key_prefix = f"rate_limit:{endpoint}:{identifier}"
            request_key = f"{key_prefix}:requests"
            block_key = f"{key_prefix}:blocked"
            
            await self.redis_client.delete(request_key, block_key)
            logger.info("Rate limit reset", identifier=identifier, endpoint=endpoint)
        except Exception as e:
            logger.error("Failed to reset Redis rate limit", error=str(e))
    
    def _reset_local_rate_limit(self, identifier: str, endpoint: str):
        """Reset rate limit in local cache"""
        cache_key = f"{endpoint}:{identifier}"
        if cache_key in self.local_cache:
            del self.local_cache[cache_key]
            logger.info("Local rate limit reset", identifier=identifier, endpoint=endpoint)
