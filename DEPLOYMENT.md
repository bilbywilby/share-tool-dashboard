# Deployment Guide — Share-Tool Dashboard

## Quick Start
bash git clone https://github.com/<username>/share-tool-dashboard.git cd share-tool-dashboard ./setup.sh && ./start-all.sh


## Docker Deployment

bash cd docker docker-compose build docker-compose up -d


## Health Checks

bash curl http://localhost:8000/health python3 cli/sherpa.py status


## Ports
| Service | Port |
|---------|------|
| UI | 5173 |
| API | 8000 |
| Sanity | 3333 |

## Troubleshooting
| Issue | Solution |
|-------|----------|
| Port conflict | `ss -tlnp \| grep :8000` |
| Container crash | `docker-compose logs backend` |
| CORS errors | Set `CORS_ORIGINS` in .env |
