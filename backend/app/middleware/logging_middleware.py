import time
from typing import Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import StreamingResponse

from app.core.logger import log_request, log_error


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        client_ip = self._get_client_ip(request)
        
        user_id: Optional[int] = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            pass
        
        try:
            response: Response = await call_next(request)
            duration = time.time() - start_time
            status_code = response.status_code
            
            log_request(
                method=request.method,
                path=request.url.path,
                status_code=status_code,
                duration=duration,
                user_id=user_id,
                client_ip=client_ip
            )
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            log_error(
                message=f"Request failed: {str(e)}",
                exception=e,
                path=request.url.path,
                method=request.method
            )
            
            log_request(
                method=request.method,
                path=request.url.path,
                status_code=500,
                duration=duration,
                user_id=user_id,
                client_ip=client_ip
            )
            
            raise

    def _get_client_ip(self, request: Request) -> Optional[str]:
        x_forwarded_for = request.headers.get("X-Forwarded-For")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        
        x_real_ip = request.headers.get("X-Real-IP")
        if x_real_ip:
            return x_real_ip
        
        try:
            return request.client.host if request.client else None
        except Exception:
            return None
