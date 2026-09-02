#!/usr/bin/env python3
"""Share-Tool API Test Suite v2.4.3"""

import requests
import sys
import time

BASE_URL = "http://localhost:8000"
# Unique username to avoid collisions
TEST_USER = {"username": f"test_{int(time.time())}", "email": f"test_{int(time.time())}@example.com", "password": "SecurePass123"}

class APITestSuite:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.passed = 0
        self.failed = 0
        
    def test(self, name, condition, msg=""):
        status = "PASS" if condition else "FAIL"
        print(f"{status}: {name}" + (f": {msg}" if msg and not condition else ""))
        if condition:
            self.passed += 1
        else:
            self.failed += 1
    
    def run_all_tests(self):
        print("\n" + "=" * 60)
        print(f"SHARE-TOOL API TEST SUITE v2.4.3")
        print("=" * 60 + "\n")
        
        print("[Health Checks]")
        resp = self.session.get(f"{BASE_URL}/health")
        self.test("Health endpoint (200)", resp.status_code == 200)
        data = resp.json()
        self.test("Has features list", "features" in data)
        self.test("Healthy status", data.get("healthy") == True)
        
        print("\n[Security Headers]")
        self.test("X-Content-Type-Options", "x-content-type-options" in resp.headers)
        self.test("X-Frame-Options", "x-frame-options" in resp.headers)
        self.test("X-Request-Duration", "x-request-duration" in resp.headers)
        
        print("\n[Registration]")
        resp = self.session.post(f"{BASE_URL}/api/auth/register", json=TEST_USER, headers={"Content-Type": "application/json"})
        self.test("Register works (200)", resp.status_code == 200)
        
        print("\n[Authentication]")
        resp = self.session.post(f"{BASE_URL}/api/auth/token", data=f"username={TEST_USER['username']}&password={TEST_USER['password']}", headers={"Content-Type": "application/x-www-form-urlencoded"})
        self.test("Login works (200)", resp.status_code == 200)
        if resp.status_code == 200:
            self.token = resp.json().get("access_token")
            self.test("Token received", len(self.token) > 0)
        self.test("Wrong password (401)", self.session.post(f"{BASE_URL}/api/auth/token", data=f"username={TEST_USER['username']}&password=WRONG", headers={"Content-Type": "application/x-www-form-urlencoded"}).status_code == 401)
        
        print("\n[Protected Endpoints]")
        if self.token:
            resp = self.session.get(f"{BASE_URL}/api/auth/profile", headers={"Authorization": f"Bearer {self.token}"})
            self.test("Profile with token (200)", resp.status_code == 200)
            if resp.status_code == 200:
                self.test("Returns correct username", resp.json().get("username") == TEST_USER["username"])
        self.test("Profile without auth (401/403)", self.session.get(f"{BASE_URL}/api/auth/profile").status_code in [401, 403])
        
        print("\n[File Operations]")
        if self.token:
            resp = self.session.get(f"{BASE_URL}/api/files/", headers={"Authorization": f"Bearer {self.token}"})
            self.test("List files (200)", resp.status_code == 200)
            if resp.status_code == 200:
                self.test("Has count field", "count" in resp.json())
        
        print("\n" + "=" * 60)
        print(f"RESULTS: {self.passed}/{self.passed+self.failed} passed ({self.failed} failed)")
        print("=" * 60 + "\n")
        return self.failed == 0

if __name__ == "__main__":
    suite = APITestSuite()
    sys.exit(0 if suite.run_all_tests() else 1)
