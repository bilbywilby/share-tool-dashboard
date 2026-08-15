#!/usr/bin/env python3
"""Share-Tool Dashboard Backend API."""

import asyncio
import json
import os
import socket
import subprocess
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
LOG_FILE = PROJECT_ROOT / "backend_logs.jsonl"

DEFAULT_PORT_BACKEND = int(os.getenv("PORT_BACKEND", "8000"))
DEFAULT_PORT_FRONTEND = int(os.getenv("PORT_FRONTEND", "5173"))
DEFAULT_PORT_SANITY = int(os.getenv("PORT_SANITY", "3333"))

SERVICES = {
    "frontend": {"dir": "frontend", "cmd": "npm run dev", "port": DEFAULT_PORT_FRONTEND},
    "studio": {"dir": "studio", "cmd": "npm run dev", "port": DEFAULT_PORT_SANITY},
    "backend": {"dir": "backend", "cmd": "python3 backend_api.py", "port": DEFAULT_PORT_BACKEND},
}

running_processes: Dict[str, object] = {}
service_start_times: Dict[str, datetime] = {}
log_buffer: List[dict] = []
ws_clients: List[WebSocket] = []

# Load persisted logs on startup
if LOG_FILE.exists():
    try:
        for line in LOG_FILE.read_text().splitlines()[-500:]:
            log_buffer.append(json.loads(line))
    except Exception:
        pass

class ServiceStatus(BaseModel):
    name: str
    status: str
    port: Optional[int] = None
    uptime: int = 0
    pid: Optional[int] = None

class DiagnosticReport(BaseModel):
    ports: Dict[str, bool]
    git_status: str
    services: Dict[str, ServiceStatus]
    timestamp: str
    workspace_dir: str

class ServiceActionResponse(BaseModel):
    success: bool
    message: str
    service_name: str

def check_port(port: int) -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            return s.connect_ex(("127.0.0.1", port)) == 0
    except Exception:
        return False

async def get_git_status() -> str:
    try:
        result = await asyncio.create_subprocess_exec(
            "git", "status", "--short",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(PROJECT_ROOT)
        )
        out, _ = await result.communicate()
        lines = [l for l in out.decode().splitlines() if l.strip()]
        return "clean" if not lines else f"{len(lines)} modified"
    except Exception:
        return "not a git repo"

def uptime(name: str) -> int:
    start = service_start_times.get(name)
    return int((datetime.now() - start).total_seconds()) if start else 0

def add_log(level: str, msg: str, source: str = ""):
    entry = {
        "level": level,
        "message": msg,
        "timestamp": datetime.now().isoformat(),
        "source": source,
    }
    log_buffer.append(entry)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass
    if len(log_buffer) > 500:
        log_buffer[:] = log_buffer[-500:]
    for ws in list(ws_clients):
        try:
            asyncio.create_task(ws.send_json({"type": "log", "data": entry}))
        except Exception:
            ws_clients.remove(ws)

def scan_existing_processes():
    """Find and register already-running dashboard services by pgrep."""
    patterns = {
        "backend": "backend_api.py",
        "frontend": "vite",
        "studio": "sanity"
    }
    for name, pattern in patterns.items():
        if name not in SERVICES:
            continue
        try:
            res = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
            pids = [p.strip() for p in res.stdout.strip().splitlines() if p.strip()]
            if pids:
                # Create simple object with pid attribute
                class ProcessObj:
                    def __init__(self, pid):
                        self.pid = pid
                        self.returncode = None
                running_processes[name] = ProcessObj(int(pids[0]))
                service_start_times[name] = datetime.now()
                add_log("INFO", f"Auto-detected {name} PID {pids[0]}", "system")
        except Exception as e:
            add_log("DEBUG", f"Scan failed for {name}: {e}", "system")

@asynccontextmanager
async def lifespan(app: FastAPI):
    add_log("INFO", "Backend starting")
    scan_existing_processes()  # ← Call here to detect existing processes
    yield
    for name, proc in list(running_processes.items()):
        try:
            if hasattr(proc, 'terminate'):
                proc.terminate()
        except Exception:
            pass

app = FastAPI(title="Share-Tool Dashboard API", version="1.1.0", lifespan=lifespan)

cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"status": "ok", "service": "share-tool-dashboard", "version": "1.1.0"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/diagnostics", response_model=DiagnosticReport)
async def diagnostics():
    ports = {str(p): check_port(p) for p in [DEFAULT_PORT_FRONTEND, DEFAULT_PORT_SANITY, DEFAULT_PORT_BACKEND]}
    services = {}
    for name, cfg in SERVICES.items():
        proc = running_processes.get(name)
        alive = proc is not None and getattr(proc, 'returncode', None) is None
        services[name] = ServiceStatus(
            name=name,
            status="running" if alive else "stopped",
            port=cfg.get("port"),
            uptime=uptime(name) if alive else 0,
            pid=proc.pid if alive else None,
        )
    return DiagnosticReport(
        ports=ports,
        git_status=await get_git_status(),
        services=services,
        timestamp=datetime.now().isoformat(),
        workspace_dir=str(PROJECT_ROOT),
    )

@app.post("/api/services/{name}/start", response_model=ServiceActionResponse)
async def start_service(name: str):
    if name not in SERVICES:
        raise HTTPException(404, f"Unknown service: {name}")
    if name in running_processes and getattr(running_processes[name], 'returncode', None) is None:
        return ServiceActionResponse(success=False, message=f"{name} already running", service_name=name)
    cfg = SERVICES[name]
    sd = PROJECT_ROOT / cfg["dir"]
    if not sd.exists():
        raise HTTPException(400, f"Directory missing: {sd}")
    proc = await asyncio.create_subprocess_shell(
        cfg["cmd"], cwd=str(sd),
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    running_processes[name] = proc
    service_start_times[name] = datetime.now()
    add_log("INFO", f"Started {name} PID {proc.pid}", name)
    async def capture_output(n: str, p):
        while True:
            line = await p.stdout.readline()
            if not line:
                break
            add_log("INFO", f"[{n}] {line.decode().strip()}", n)
    asyncio.create_task(capture_output(name, proc))
    return ServiceActionResponse(success=True, message=f"Started {name} PID {proc.pid}", service_name=name)

@app.post("/api/services/{name}/stop", response_model=ServiceActionResponse)
async def stop_service(name: str):
    if name not in running_processes:
        raise HTTPException(404, f"{name} not running")
    proc = running_processes[name]
    if hasattr(proc, 'terminate'):
        proc.terminate()
    else:
        proc.terminate()
    try:
        await asyncio.wait_for(proc.wait(), timeout=5)
    except asyncio.TimeoutError:
        if hasattr(proc, 'kill'):
            proc.kill()
        await proc.wait()
    del running_processes[name]
    service_start_times.pop(name, None)
    add_log("INFO", f"Stopped {name}", name)
    return ServiceActionResponse(success=True, message=f"Stopped {name}", service_name=name)

@app.get("/api/logs")
async def get_logs(limit: int = 100, level: Optional[str] = None, source: Optional[str] = None):
    logs = log_buffer[-limit:]
    if level:
        logs = [l for l in logs if l.get("level", "").upper() == level.upper()]
    if source:
        logs = [l for l in logs if (l.get("source") or "").lower() == source.lower()]
    return {"logs": logs, "total": len(log_buffer)}

@app.websocket("/ws/logs")
async def ws_logs(websocket: WebSocket):
    await websocket.accept()
    ws_clients.append(websocket)
    await websocket.send_json({"type": "logs", "data": log_buffer[-50:]})
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        if websocket in ws_clients:
            ws_clients.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend_api:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=DEFAULT_PORT_BACKEND,
        reload=True,
    )
