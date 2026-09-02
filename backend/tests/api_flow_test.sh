#!/bin/bash
#===============================================================================
# api_flow_test.sh — regression test for the share-tool-dashboard backend API.
# Exercises: register -> login -> list files -> upload -> duplicate/validation
# errors. Run this after any backend change to confirm nothing broke.
#
# Requires: uvicorn already running (uvicorn main:app --reload) in another pane.
#===============================================================================
BASE="http://127.0.0.1:8000"
PASS=0
FAIL=0

check() {
    local label="$1" expected="$2" actual="$3"
    if [ "$expected" = "$actual" ]; then
        echo "  ✓ $label -> $actual"
        PASS=$((PASS+1))
    else
        echo "  ✗ $label -> got $actual, expected $expected"
        FAIL=$((FAIL+1))
    fi
}

echo "=== API flow test — $(date) ==="
echo "Target: $BASE"
echo ""

# Use a timestamp-suffixed username so repeat runs don't collide on "duplicate"
UNAME="testuser_$(date +%s)"
EMAIL="${UNAME}@example.com"
PASSWORD="TestPass123!"

echo "--- 1. Register ---"
REG_RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"$UNAME\",\"password\":\"$PASSWORD\",\"email\":\"$EMAIL\"}")
REG_CODE=$(echo "$REG_RESP" | tail -1)
REG_BODY=$(echo "$REG_RESP" | sed '$d')
echo "  Body: $REG_BODY"
check "Register" "200" "$REG_CODE"

echo ""
echo "--- 2. Login (get token) ---"
TOKEN_RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE/api/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=$UNAME&password=$PASSWORD")
TOKEN_CODE=$(echo "$TOKEN_RESP" | tail -1)
TOKEN_BODY=$(echo "$TOKEN_RESP" | sed '$d')
echo "  Body: $TOKEN_BODY"
check "Login" "200" "$TOKEN_CODE"

TOKEN=$(echo "$TOKEN_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin).get('access_token',''))" 2>/dev/null)

echo ""
echo "--- 3. List files (unauthenticated) ---"
NOAUTH_RESP=$(curl -s -w "\n%{http_code}" "$BASE/api/files/")
NOAUTH_CODE=$(echo "$NOAUTH_RESP" | tail -1)
echo "  Body: $(echo "$NOAUTH_RESP" | sed '$d')"
echo "  (Note: currently allowed unauthenticated — flag if this should require auth)"

echo ""
echo "--- 4. List files (authenticated) ---"
if [ -n "$TOKEN" ]; then
    AUTH_RESP=$(curl -s -w "\n%{http_code}" "$BASE/api/files/" -H "Authorization: Bearer $TOKEN")
    AUTH_CODE=$(echo "$AUTH_RESP" | tail -1)
    echo "  Body: $(echo "$AUTH_RESP" | sed '$d')"
    check "List files (auth)" "200" "$AUTH_CODE"
else
    echo "  SKIPPED — no token extracted"
    FAIL=$((FAIL+1))
fi

echo ""
echo "--- 5. Upload a test file (authenticated) ---"
echo "hello world" > /tmp/test_upload.txt
if [ -n "$TOKEN" ]; then
    UPLOAD_RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE/api/files/upload" \
      -H "Authorization: Bearer $TOKEN" -F "file=@/tmp/test_upload.txt")
    UPLOAD_CODE=$(echo "$UPLOAD_RESP" | tail -1)
    echo "  Body: $(echo "$UPLOAD_RESP" | sed '$d')"
    check "Upload" "200" "$UPLOAD_CODE"
else
    echo "  SKIPPED — no token extracted"
    FAIL=$((FAIL+1))
fi

echo ""
echo "--- 6. Register duplicate (expect 400) ---"
DUP_RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"$UNAME\",\"password\":\"$PASSWORD\",\"email\":\"$EMAIL\"}")
DUP_CODE=$(echo "$DUP_RESP" | tail -1)
echo "  Body: $(echo "$DUP_RESP" | sed '$d')"
check "Duplicate register" "400" "$DUP_CODE"

echo ""
echo "--- 7. Malformed register (expect 422) ---"
BAD_RESP=$(curl -s -w "\n%{http_code}" -X POST "$BASE/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"incomplete_user"}')
BAD_CODE=$(echo "$BAD_RESP" | tail -1)
echo "  Body: $(echo "$BAD_RESP" | sed '$d')"
check "Malformed register" "422" "$BAD_CODE"

echo ""
echo "=== Summary: $PASS passed, $FAIL failed ==="
[ "$FAIL" -eq 0 ] && exit 0 || exit 1
