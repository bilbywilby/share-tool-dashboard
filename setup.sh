#!/usr/bin/env bash
set -e
echo "Installing backend deps..."
cd backend && pip install -q -r requirements.txt && cd ..
echo "Installing frontend deps..."
cd frontend && npm install && cd ..
echo "Installing studio deps..."
cd studio && npm install && cd ..
echo "Done. Start with: cd backend && python3 backend_api.py"
