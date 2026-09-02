"""Share-Tool Dashboard Backend — Application Entry Point"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth_router, files_router
from middlewares import SecurityHeadersMiddleware, RequestLoggingMiddleware

app = FastAPI(
    title="Share-Tool API",
    version="2.4.0-secured",
    description="Secure file sharing API with JWT authentication, rate limiting, and input validation",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security headers middleware
app.add_middleware(SecurityHeadersMiddleware)

# Request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# Include routers
app.include_router(auth_router)
app.include_router(files_router)

@app.get("/")
async def root():
    return {
        "status": "ok",
        "service": "share-tool-backend",
        "version": "2.4.0-secured",
        "documentation": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "healthy": True,
        "features": ["jwt", "bcrypt", "download", "profile", "rate-limiting", "input-validation"],
        "security": ["headers", "logging", "validation"],
        "version": "2.4.0-secured"
    }

@app.get("/metrics")
async def get_metrics():
    """Simple metrics endpoint (can be expanded for Prometheus)."""
    return {
        "service": "share-tool-backend",
        "uptime": "see logs",
        "features_enabled": ["authentication", "file-management", "rate-limiting"]
    }
