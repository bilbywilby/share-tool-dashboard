#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard
mkdir -p docker

cat > docker/docker-compose.yml << 'COMPOSE_EOF'
version: '3.8'
services:
  api:
    build:
      context: ..
      dockerfile: docker/Dockerfile.api
    ports:
      - "${API_PORT:-8000}:8000"
    environment:
      - DATABASE_URL=postgresql://${DB_USER:-sharetool}:${DB_PASSWORD:-local_dev_pass}@db:5432/${DB_NAME:-sharetool}
      - REDIS_URL=redis://redis:6379
      - CORS_ORIGINS=["http://localhost:${FE_PORT:-5173}"]
    depends_on:
      - db
      - redis
    volumes:
      - ../backend:/app/backend

  frontend:
    build:
      context: ..
      dockerfile: docker/Dockerfile.frontend
    ports:
      - "${FE_PORT:-5173}:5173"
    depends_on:
      - api
    volumes:
      - ../src:/app/src

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=${DB_USER:-sharetool}
      - POSTGRES_PASSWORD=${DB_PASSWORD:-local_dev_pass}
      - POSTGRES_DB=${DB_NAME:-sharetool}
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  pgdata:
COMPOSE_EOF

cat > docker/Dockerfile.api << 'DOCKERFILE_API_EOF'
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y gcc postgresql-client && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
DOCKERFILE_API_EOF

cat > docker/Dockerfile.frontend << 'DOCKERFILE_FE_EOF'
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
DOCKERFILE_FE_EOF
