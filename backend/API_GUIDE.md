# Share-Tool API Documentation v2.4.1

## Overview
Secure file sharing backend with JWT authentication, bcrypt password hashing, and comprehensive input validation.

**Base URL:** `http://localhost:8000`  
**Documentation:** `http://localhost:8000/docs` (Swagger) | `http://localhost:8000/redoc`

## Security Features
- ✅ JWT tokens (30-minute expiry)
- ✅ bcrypt password hashing
- ✅ Input validation (email, username, password strength)
- ✅ Rate limiting (100 req/min per IP)
- ✅ Security headers (CSP, HSTS, X-Frame-Options)
- ✅ Path traversal protection
- ✅ Request logging/auditing

---

## Authentication Flow

### 1. Register New Userbash
curl -X POST http://localhost:8000/api/auth/register 
-H "Content-Type: application/json" 
-d '{"username":"alice","email":"alice@example.com","password":"SecurePass123"}'
Response:Response:Response:{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com",
  "message": "Account created successfully"
}Validation Rules:

Username: 3-30 alphanumeric characters
Email: Valid email format
Password: Min 8 chars, uppercase, lowercase, digit required


2. Login (Get JWT Token)curl -X POST http://localhost:8000/api/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=SecurePass123"Response:{
  "access_token": "eyJhbG...",
  "token_type": "bearer",
  "expires_in": 1800
}Important: Token expires after 30 minutes. Store securely!

3. Use Token for Protected EndpointsTOKEN="eyJhbGci..."  # From login response
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/auth/profile
Protected Endpoints
Get ProfileGET /api/auth/profile
Headers: Authorization: Bearer <token>Update ProfilePOST /api/auth/profile/update
Headers: Authorization: Bearer <token>
Body: {"email":"new@example.com"} OR {"current_password":"old","new_password":"new"}List FilesGET /api/files
Headers: Authorization: Bearer <token>Upload FilePOST /api/files/upload
Headers: Authorization: Bearer <token>
Multipart: file=@myfile.txt
Max size: 50MBDownload FileGET /api/files/{filename}
Headers: Authorization: Bearer <token>Delete FileDELETE /api/files/{filename}
Headers: Authorization: Bearer <token>
Health & Monitoring
Health CheckGET /healthResponse:{
  "healthy": true,
  "features": ["jwt", "bcrypt", "download", "profile", "rate-limiting", "input-validation"],
  "security": ["headers", "logging", "validation"],
  "version": "2.4.1-login-fix"
}MetricsGET /metrics
Error Codes
CodeMeaningAction400Bad RequestInvalid input validation401UnauthorizedInvalid credentials403ForbiddenInvalid/expired token404Not FoundResource doesn't exist409ConflictResource already exists413Payload Too LargeFile exceeds 50MB429Rate LimitedWait 60 seconds500Server ErrorCheck server logs

Rate Limiting

Limit: 100 requests per minute per IP
Window: 60 seconds
Header: Retry-After: 60 when exceeded


Security Headers Applied

X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000
Content-Security-Policy: default-src 'self'
Cache-Control: no-store, no-cache, must-revalidate


Quick Start Script#!/bin/bash
# Start server
cd ~/share-tool-dashboard/backend
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000

# Test in another terminal
curl http://localhost:8000/healthEOF
echo "✓ API_GUIDE.md created"
─────────────────────────────────────────────
STEP 3: Create startup script
─────────────────────────────────────────────
echo ""
echo "=== Step 3: Creating startup script ==="
cat > start_server.sh << 'EOF'
#!/bin/bash
Share-Tool Backend Startup Script
Version: 2.4.1
set -e
SCRIPT_DIR="(cd"(cd "(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
echo "🚀 Starting Share-Tool Backend..."
echo "   Directory: $(pwd)"
Activate virtual environment
if [ -f ".venv/bin/activate" ]; then
source .venv/bin/activate
echo "✅ Virtual environment activated"
else
echo "❌ Virtual environment not found"
exit 1
fi
Check dependencies
python3 -c "import fastapi, uvicorn, sqlalchemy, bcrypt, jose" 2>/dev/null || {
echo "⚠️  Installing dependencies..."
pip install -q fastapi uvicorn sqlalchemy bcrypt python-jose
}
Check JWT secret
if [ ! -f ".jwt_secret" ]; then
echo "⚠️  Generating JWT secret..."
python3 -c "import secrets; print(secrets.token_urlsafe(32))" > .jwt_secret
fi
Kill existing server
pkill -f "uvicorn main:app" 2>/dev/null || true
sleep 1
Start server
echo "📡 Starting server on http://0.0.0.0:8000"
echo "📖 Docs:   http://localhost:8000/docs"
echo "💚 Health: http://localhost:8000/health"
exec uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
