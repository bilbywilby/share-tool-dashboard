"""Authentication utilities: password hashing and JWT token generation."""
import bcrypt
import secrets
import os
from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Optional

# Load secret immediately at module level
JWT_SECRET_FILE = os.path.join(os.path.dirname(__file__), '.jwt_secret')

if os.path.exists(JWT_SECRET_FILE):
    with open(JWT_SECRET_FILE, 'r') as f:
        JWT_SECRET_KEY = f.read().strip()
else:
    JWT_SECRET_KEY = secrets.token_urlsafe(32)
    with open(JWT_SECRET_FILE, 'w') as f:
        f.write(JWT_SECRET_KEY)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception:
        return False

def create_access_token(user_id: int, username: str, expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    """Create JWT access token."""
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    to_encode = {
        "sub": str(user_id),
        "username": username,
        "exp": expire,  # ISO format datetime
        "iat": datetime.utcnow()
    }
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> Optional[dict]:
    """Decode JWT access token."""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        print(f"[DEBUG JWT_ERROR] {type(e).__name__}: {e}")
        return None
