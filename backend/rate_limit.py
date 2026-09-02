"""Simple in-memory rate limiter."""
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

# Rate limit configuration
RATE_LIMIT_REQUESTS = 100  # requests per window
RATE_LIMIT_WINDOW_SECONDS = 60  # 1 minute window

# In-memory store: {client_ip: [(timestamp1), (timestamp2), ...]}
request_history = defaultdict(list)

def check_rate_limit(request: Request):
    """Check if client exceeds rate limit."""
    client_ip = request.client.host if request.client else "unknown"
    now = datetime.utcnow()
    window_start = now - timedelta(seconds=RATE_LIMIT_WINDOW_SECONDS)
    
    # Clean old entries
    request_history[client_ip] = [
        ts for ts in request_history[client_ip] 
        if ts > window_start
    ]
    
    # Check if exceeded
    if len(request_history[client_ip]) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please retry after 60 seconds.",
            headers={"Retry-After": "60"}
        )
    
    # Record this request
    request_history[client_ip].append(now)
    return True
