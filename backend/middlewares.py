"""Security middleware for FastAPI application."""
from fastapi import Request, Response
from fastapi.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        
        # Remove server banner
        if "server" in response.headers:
            del response.headers["server"]
        
        return response

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests for auditing."""
    
    async def dispatch(self, request: Request, call_next):
        start_time = datetime.utcnow()
        
        # Log request
        path = request.url.path
        method = request.method
        client_host = request.client.host if request.client else "unknown"
        
        print(f"[REQUEST] {method} {path} from {client_host}")
        
        try:
            response = await call_next(request)
            
            # Log response
            duration = (datetime.utcnow() - start_time).total_seconds()
            print(f"[RESPONSE] {method} {path} -> {response.status_code} ({duration:.3f}s)")
            
            # Add timing header
            response.headers["X-Request-Duration"] = f"{duration:.3f}s"
            response.headers["X-Request-ID"] = request.headers.get("x-request-id", "none")
            
            return response
            
        except Exception as e:
            duration = (datetime.utcnow() - start_time).total_seconds()
            print(f"[ERROR] {method} {path} -> Exception after {duration:.3f}s: {e}")
            raise
