import json
from typing import Optional, Any
import threading

import redis
from redis import Redis, ConnectionPool

from app.config import settings
from app.core.logger import log_info, log_warning


DEFAULT_CACHE_TTL = 300

CACHE_KEY_PREFIX = "furryhome:cache:"
CACHE_KEY_FEATURED_PETS = CACHE_KEY_PREFIX + "pets:featured"
CACHE_KEY_FEATURED_PRODUCTS = CACHE_KEY_PREFIX + "products:featured"
CACHE_KEY_PRODUCTS_LIST = CACHE_KEY_PREFIX + "products:list"
CACHE_KEY_PETS_LIST = CACHE_KEY_PREFIX + "pets:list"


class CacheManager:
    _instance = None
    _lock = threading.Lock()
    _pool: Optional[ConnectionPool] = None
    _client: Optional[Redis] = None
    _enabled: bool = True
    _initialized: bool = False

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def _ensure_initialized(self) -> None:
        if self._initialized:
            return
        
        with self._lock:
            if self._initialized:
                return
            
            self._enabled = settings.REDIS_ENABLED
            
            if not self._enabled:
                log_warning("Redis cache is disabled")
                self._initialized = True
                return
            
            try:
                redis_kwargs = {
                    "host": settings.REDIS_HOST,
                    "port": settings.REDIS_PORT,
                    "db": settings.REDIS_DB,
                    "decode_responses": False,
                    "socket_timeout": 3,
                    "socket_connect_timeout": 3,
                    "socket_keepalive": True,
                }
                
                if settings.REDIS_PASSWORD:
                    redis_kwargs["password"] = settings.REDIS_PASSWORD
                
                self._pool = ConnectionPool(**redis_kwargs)
                self._client = Redis(connection_pool=self._pool)
                
                self._client.ping()
                log_info(f"Redis cache connected: {settings.REDIS_HOST}:{settings.REDIS_PORT}, db={settings.REDIS_DB}")
                self._initialized = True
            except Exception as e:
                log_warning(f"Redis connection failed, cache disabled: {e}")
                self._enabled = False
                self._client = None
                self._initialized = True

    @property
    def is_enabled(self) -> bool:
        self._ensure_initialized()
        return self._enabled and self._client is not None

    def _serialize(self, data: Any) -> bytes:
        if isinstance(data, (list, dict)):
            return json.dumps(data, ensure_ascii=False, default=str).encode('utf-8')
        if hasattr(data, "model_dump"):
            return json.dumps(data.model_dump(), ensure_ascii=False, default=str).encode('utf-8')
        if hasattr(data, "dict"):
            return json.dumps(data.dict(), ensure_ascii=False, default=str).encode('utf-8')
        return str(data).encode('utf-8')

    def _deserialize(self, data: bytes) -> Any:
        try:
            return json.loads(data.decode('utf-8'))
        except (json.JSONDecodeError, TypeError, UnicodeDecodeError):
            return data

    def get(self, key: str) -> Optional[Any]:
        if not self.is_enabled:
            return None
        
        try:
            data = self._client.get(key)
            if data is None:
                return None
            return self._deserialize(data)
        except Exception as e:
            log_warning(f"Redis get error: {e}")
            return None

    def set(self, key: str, value: Any, ttl: int = DEFAULT_CACHE_TTL) -> bool:
        if not self.is_enabled:
            return False
        
        try:
            serialized = self._serialize(value)
            if ttl > 0:
                self._client.setex(key, ttl, serialized)
            else:
                self._client.set(key, serialized)
            return True
        except Exception as e:
            log_warning(f"Redis set error: {e}")
            return False

    def delete(self, key: str) -> bool:
        if not self.is_enabled:
            return False
        
        try:
            self._client.delete(key)
            return True
        except Exception as e:
            log_warning(f"Redis delete error: {e}")
            return False

    def delete_pattern(self, pattern: str) -> int:
        if not self.is_enabled:
            return 0
        
        try:
            keys = self._client.keys(pattern)
            if keys:
                return self._client.delete(*keys)
            return 0
        except Exception as e:
            log_warning(f"Redis delete_pattern error: {e}")
            return 0

    def clear_all(self) -> bool:
        if not self.is_enabled:
            return False
        
        try:
            self._client.flushdb()
            return True
        except Exception as e:
            log_warning(f"Redis flushdb error: {e}")
            return False

    def delete_pets_cache(self) -> int:
        count = 0
        count += self.delete_pattern(CACHE_KEY_PREFIX + "pets:*")
        log_info(f"Cleared pets cache keys: {count}")
        return count

    def delete_products_cache(self) -> int:
        count = 0
        count += self.delete_pattern(CACHE_KEY_PREFIX + "products:*")
        log_info(f"Cleared products cache keys: {count}")
        return count

    def build_list_key(self, base_key: str, **kwargs) -> str:
        parts = [base_key]
        for k, v in sorted(kwargs.items()):
            if v is not None:
                parts.append(f"{k}:{v}")
        return ":".join(parts)


cache_manager = CacheManager()


def get_cache() -> CacheManager:
    return cache_manager
