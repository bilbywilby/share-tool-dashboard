from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socket
import subprocess
from pathlib import Path
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Share-Tool Diagnostics API")

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

def check_port(port: int, host: str = "127.0.0.1", timeout: float = 0.4) -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex((host, port)) == 0
    except Exception as e:
        logger.debug(f"Port check failed: {e}")
        return False

def get_git_status(workspace_dir: Path) -> dict:
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=workspace_dir,
            capture_output=True,
            text=True,
            timeout=3
        )
        lines = result.stdout.strip().split("\n") if result.stdout.strip() else []
        return {
            "status": "clean" if not lines else "modified",
            "changed_files": len(lines),
            "raw": result.stdout.strip()[:500]
        }
    except Exception as e:
        return {"status": "unknown", "error": str(e)}

WORKSPACE_DIR = Path("~/share-tool-dashboard").expanduser()
PORTS_TO_CHECK = [5173, 3333, 8000, 4173]

SERVICES = {
    "frontend": {"port": 5173, "process": "vite"},
    "studio": {"port": 3333, "process": "sanity"},
    "backend": {"port": 8000, "process": "uvicorn"}
}

@app.get("/")
def root():
    return {"status": "ok", "version": "1.0.0"}

@app.get("/api/diagnostics")
def diagnostics():
    return {
        "ports": {str(p): check_port(p) for p in PORTS_TO_CHECK},
        "git_status": get_git_status(WORKSPACE_DIR),
        "package_valid": (WORKSPACE_DIR / "package.json").exists(),
        "import_issues": [],
        "services": {
            name: {
                "port": info["port"],
                "status": "running" if check_port(info["port"]) else "stopped"
            }
            for name, info in SERVICES.items()
        },
        "workspace_dir": str(WORKSPACE_DIR),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/api/ports")
def get_ports(ports: str):
    try:
        port_list = [int(p.strip()) for p in ports.split(",")]
        return {"ports": {str(p): check_port(p) for p in port_list}}
    except ValueError:
        return {"error": "Invalid port format"}

@app.post("/api/cleanup")
def cleanup():
    return {"success": True, "cleaned_paths": [], "errors": []}

@app.get("/api/logs")
def logs(limit: int = 50):
    log_file = WORKSPACE_DIR / "backend" / "backend.log"
    log_lines = []
    if log_file.exists():
        with open(log_file) as f:
            log_lines = f.readlines()[-limit:]
    return {
        "logs": [{"message": line.strip()} for line in log_lines],
        "total": len(log_lines)
    }
