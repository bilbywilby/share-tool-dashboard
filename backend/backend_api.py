#!/usr/bin/env python3
"""Share-Tool Dashboard Backend API."""

import asyncio
import json
import re
import socket
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SERVICES = {
    "frontend": {"dir": "frontend", "cmd": "npm run dev", "port": 5173},
    "studio": {"dir": "studio", "cmd": "npm run dev", "port": 3333},
    "backend": {"dir": "backend", "cmd": "python3 backend_api.py", "port": 8000},
}

running_processes: Dict[str, subprocess.Popen] = {}
service_start_times: Dict[str, datetime] = {}
log_buffer: List[dict] = []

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
    import subprocess as sp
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
    log_buffer.append({"level": level, "message": msg, "timestamp": datetime.now().isoformat(), "source": source})

@asynccontextmanager
async def lifespan(app: FastAPI):
    add_log("INFO", "Backend starting")
    yield
    for name, proc in list(running_processes.items()):
        try:
            proc.terminate()
        except Exception:
            pass

app = FastAPI(title="Share-Tool Dashboard API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"status": "ok", "service": "share-tool-dashboard", "version": "1.0.0"}

@app.get("/api/diagnostics", response_model=DiagnosticReport)
async def diagnostics():
    ports = {str(p): check_port(p) for p in [5173, 3333, 8000]}
    services = {}
    for name, cfg in SERVICES.items():
        proc = running_processes.get(name)
        alive = proc is not None and proc.returncode is None
        services[name] = ServiceStatus(
            name=name, status="running" if alive else "stopped",
            port=cfg.get("port"), uptime=uptime(name) if alive else 0,
            pid=proc.pid if alive else None,
        )
    return DiagnosticReport(
        ports=ports, git_status=await get_git_status(),
        services=services, timestamp=datetime.now().isoformat(),
        workspace_dir=str(PROJECT_ROOT),
    )

@app.post("/api/services/{name}/start", response_model=ServiceActionResponse)
async def start_service(name: str):
    if name not in SERVICES:
        raise HTTPException(404, f"Unknown service: {name}")
    if name in running_processes and running_processes[name].returncode is None:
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
    return ServiceActionResponse(success=True, message=f"Started {name} PID {proc.pid}", service_name=name)

@app.post("/api/services/{name}/stop", response_model=ServiceActionResponse)
async def stop_service(name: str):
    if name not in running_processes:
        raise HTTPException(404, f"{name} not running")
    proc = running_processes[name]
    proc.terminate()
    try:
        await asyncio.wait_for(proc.wait(), timeout=5)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
    del running_processes[name]
    service_start_times.pop(name, None)
    add_log("INFO", f"Stopped {name}", name)
    return ServiceActionResponse(success=True, message=f"Stopped {name}", service_name=name)

@app.get("/api/logs")
async def get_logs(limit: int = 100):
    return {"logs": log_buffer[-limit:], "total": len(log_buffer)}

@app.websocket("/ws/logs")
async def ws_logs(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_json({"type": "logs", "data": log_buffer[-50:]})
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend_api:app", host="0.0.0.0", port=8000, reload=True)
