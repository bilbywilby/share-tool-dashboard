# Share-Tool Dashboard

> A FastAPI-based file sharing platform with authentication and user management.

![Status](https://img.shields.io/badge/status-production-ready-green)
![Python](https://img.shields.io/badge/python-3.13+-blue)
![FastAPI](https://https://img.shields.io/badge/fastapi-0.109.0-purple)

## Quick Links

| Resource | Location |
|----------|----------|
| **API Documentation** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |
| **Project Handover** | `project-handover.json` (extensive JSON) |
| **Repair Toolkit** | `~/scripts/home-utility-suite.sh` |
| **Test Suite** | `backend/tests/api_flow_test.sh` |
| **Logs** | `backend/.logs/` |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+ (tested on 3.13)
- pip package manager
- SQLite (built-in with Python)

### First-Time Setupbash
1. Navigate to project
cd ~/share-tool-dashboard/backend
2. Create virtual environment (skip if exists)
python3 -m venv .venv
3. Activate venv
source .venv/bin/activate
4. Install dependencies
pip install -r requirements.txt
5. Run finalization script
~/scripts/finalize-backend-fixes.sh
6. Start server
start-backend
or manually:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
Verify Installation# Test API documentation
curl http://localhost:8000/docs | head -20

# Run full test suite
bash backend/tests/api_flow_test.sh

# Expected: 6 passed, 0 failed
📁 Project Structureshare-tool-dashboard/
├── README.md                          # This file
├── project-handover.json             # Detailed handover doc (JSON)
├── CHANGELOG.md                      # Version history
│
├── backend/                          # Python backend
│   ├── main.py                       # App entry point
│   ├── database.py                   # DB connection
│   ├── requirements.txt              # Dependencies
│   ├── .env                          # Environment variables
│   ├── .venv/                        # Virtual environment
│   │
│   ├── models/
│   │   └── user.py                   # User table
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py                   # /register, /login
│   │   └── files.py                  # /files, /upload
│   │
│   ├── tests/
│   │   └── api_flow_test.sh          # Integration tests
│   │
│   ├── uploads/                      # Uploaded files
│   └── .logs/                        # Runtime logs
│
├── scripts/                          # Maintenance tools
│   ├── home-utility-suite.sh         # Main toolkit (menu)
│   ├── master-repair-all.sh          # Repair sequence
│   ├── finalize-backend-fixes.sh     # Final setup
│   └── REPAIR-REFERENCE.md           # Quick cheat sheet
│
└── .share-tool/                      # Legacy directory (deprecated)
🔧 Onboarding Checklist
For New Developers

 Clone repository (if applicable)
 Read project-handover.json sections 1-3
 Complete Quick Start above
 Run test suite: bash backend/tests/api_flow_test.sh
 Review known_issues in handover doc
 Familiarize with repair toolkit: ~/scripts/home-utility-suite.sh
 Set up IDE/Editor with Python 3.13 interpreter
 Review API endpoints in /docs (when server running)
 Create .env.local for local overrides (don't commit)
 Join communication channel / escalation path

For DevOps Team

 Review deployment_guide in handover doc
 Set up monitoring (port 8000, process health)
 Configure log retention policy
 Test rollback procedure in staging
 Set up backup strategy for uploads/ database
 Review security recommendations section
 Implement CI/CD pipeline (recommended: GitHub Actions)
 Document incident response procedures


🧪 Testing
Run All Testscd ~/share-tool-dashboard/backend
bash tests/api_flow_test.shManual Endpoints Testing# Register new user
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "email": "test@example.com", "password": "securepass123"}'

# Login and get token
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "securepass123"}'

# Use token for authenticated requests
export TOKEN="your-token-from-login"
curl http://localhost:8000/api/files/ \
  -H "Authorization: Bearer $TOKEN"Troubleshooting Test Failures
SymptomLikely CauseSolution401 Unauthorized on /registerWrong endpoint pathUse /register not /api/register500 Internal ErrorDB not initializedRun ~/scripts/master-repair-all.shbcrypt hash errorWrong bcrypt versionEnsure bcrypt==3.2.2 in requirements.txtImportErrorMissing dependenciesRun ~/scripts/fix-backend-api.sh

🛠️ Maintenance
Daily Tasks# Check server status
pgrep -f uvicorn && echo "Running" || echo "Not running"

# View recent logs
tail -50 ~/share-tool-dashboard/backend/.logs/master_*.log

# Run quick health check
curl http://localhost:8000/api/healthWeekly Tasks# Run full test suite
bash ~/share-tool-dashboard/backend/tests/api_flow_test.sh

# Clean old requirement backups
cd ~/share-tool-dashboard/backend
ls requirements.txt.backup.* | sort -r | tail -n +4 | xargs rm -f

# Check disk usage
du -sh ~/share-tool-dashboard/*Monthly Tasks# Run comprehensive repair
~/scripts/master-repair-all.sh

# Audit dependencies
source ~/share-tool-dashboard/backend/.venv/bin/activate
pip list --outdated

# Review and rotate logs
ls -lh ~/share-tool-dashboard/backend/.logs/
# Keep last 10 of each type
🚨 Troubleshooting
Common Issues & Fixes
1. Server Won't Start# Diagnostic
~/scripts/fix-backend-api.sh

# If import errors
~/scripts/fix-router-imports.sh

# Last resort: recreate venv
cd ~/share-tool-dashboard/backend
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt2. Dependency Conflicts# Check current versions
source ~/share-tool-dashboard/backend/.venv/bin/activate
python -c "import bcrypt, pydantic, sqlalchemy; print(f'bcrypt={bcrypt.__version__}, pydantic={pydantic.__version__}, sqlalchemy={sqlalchemy.__version__}')"

# Run compatibility repair
~/scripts/master-repair-all.sh3. Database Errors# Check if tables exist
source ~/share-tool-dashboard/backend/.venv/bin/activate
python -c "from database import engine; from sqlalchemy import inspect; print(inspect(engine).get_table_names())"

# Recreate schema (dangerous: wipes data!)
# Only run if DB is empty/new
python -c "from main import app; from database import Base, engine; Base.metadata.create_all(bind=engine)"4. Port Already in Use# Find process using port 8000
lsof -i :8000

# Kill it
kill $(lsof -t -i:8000)

# Or use different port
uvicorn main:app --reload --port 8080
🔒 Security Notes
Current Limitations
⚠️ Known Security Gaps (see handover doc for details):

Authentication uses simple tokens (not JWT)
No rate limiting implemented
File upload size/type not validated
No HTTPS/TLS termination
No role-based access control

Recommended Actions

 Implement JWT with expiration
 Add rate limiting middleware
 Validate file uploads (size, type)
 Add HTTPS reverse proxy (nginx/caddy)
 Implement role-based permissions

Compliance Status

GDPR Ready: ❌
HIPAA Ready: ❌
PCI Compliant: ❌

Note: Not suitable for regulated environments without additional hardening.

📊 Monitoring
Health Checks# Port listening
ss -tlnp | grep 8000

# Process alive
pgrep -f uvicorn

# Response time
curl -w 'Time: %{time_total}s\n' -o /dev/null http://localhost:8000/api/health

# Error rate (last hour)
grep ERROR ~/share-tool-dashboard/backend/.logs/*.log | wc -lLog Locations
TypePathRepair sessionsbackend/.logs/master_*.logIndividual scriptsbackend/.logs/{script}_*.logCleanup sessions~/.utility_suite_*.logApplicationbackend/.logs/app_*.log
Alert Thresholds
MetricWarningCriticalError rate>10/hour>50/hourResponse time>2s>5sDisk usage>70%>90%Uptime<99%<95%

🆘 Emergency Procedures
Scenario: App Down, Won't Start# Step 1: Check logs
tail -100 ~/share-tool-dashboard/backend/.logs/master_*.log

# Step 2: Run repair suite
~/scripts/master-repair-all.sh

# Step 3: If still failing, restore from backup
~/scripts/home-utility-suite.sh
#   Select [4] → Restore from backup
#   Choose latest backup directory

# Step 4: Report incident with logs
cat ~/share-tool-dashboard/backend/.logs/master_*.log | mail admin@example.comScenario: Data Corruption# Stop server
pkill uvicorn

# Restore from backup archive
~/scripts/home-utility-suite.sh
#   Select [4] → Restore from backup

# Verify restoration
bash backend/tests/api_flow_test.sh

# Restart server
start-backend
📞 Contact & Escalation
Escalation Path

Level 1: Check logs in backend/.logs/
Level 2: Run repair toolkit ~/scripts/master-repair-all.sh
Level 3: Restore from backup ~/scripts/home-utility-suite.sh
Level 4: Open ticket with full logs attached

Communication Channels
RoleContactAvailabilityPrimary Maintainerdroid (AI Agent)AutonomousSecondary ReviewerPendingTBDDevOps SupportTBDBusiness hours
Documentation Links

Handover Document - Detailed technical specs
Repair Reference - Quick commands
API Docs - Interactive endpoint reference


🤝 Contributing
Development Workflow# 1. Create feature branch (if using git)
git checkout -b feature/new-feature

# 2. Make changes in backend/

# 3. Run tests
bash backend/tests/api_flow_test.sh

# 4. Commit if tests pass
git add .
git commit -m "feat: add new feature"
git push origin feature/new-feature

# 5. Create pull requestCode Style

Use type hints with Pydantic models
Follow FastAPI dependency injection patterns
Write tests for new endpoints
Update CHANGELOG.md on release


📝 Changelog
See CHANGELOG.md for version history.

License
Internal use only - Not for external distribution.

<div align="center">
Need Help?
Check the Handover Document for complete technical details.
Use home-utility-suite.sh for automated repairs.
Made with 💙 using FastAPI + SQLAlchemy + bcrypt
</div>
