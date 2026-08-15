#!/usr/bin/env python3
"""Share-Tool Dashboard CLI (sherpa)."""

import argparse
import requests
import sys

BASE = "http://localhost:8000"

def api(method, endpoint):
    try:
        r = getattr(requests, method)(BASE + endpoint, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        print("Backend not running. Start: cd backend && python3 backend_api.py")
        sys.exit(1)

def cmd_status(args):
    print("\n=== Workspace Status ===")
    d = api("get", "/api/diagnostics")
    print("\nServices:")
    for name, info in d["services"].items():
        icon = "[OK]" if info["status"] == "running" else "[--]"
        port = str(info.get("port") or "N/A")
        up = str(info.get("uptime", 0)) + "s" if info.get("uptime", 0) > 0 else ""
        print("  " + icon + " " + name.ljust(12) + " :" + port.ljust(6) + " " + up)
    print()

def cmd_start(args):
    r = api("post", "/api/services/" + args.service + "/start")
    print(r["message"])

def cmd_stop(args):
    r = api("post", "/api/services/" + args.service + "/stop")
    print(r["message"])

def main():
    p = argparse.ArgumentParser(prog="sherpa", description="Share-Tool Dashboard CLI")
    sub = p.add_subparsers(dest="command")
    sub.add_parser("status")
    sp = sub.add_parser("start")
    sp.add_argument("service", choices=["frontend", "studio", "backend"])
    sp = sub.add_parser("stop")
    sp.add_argument("service", choices=["frontend", "studio", "backend"])
    args = p.parse_args()
    if not args.command:
        p.print_help()
        sys.exit(0)
    {"status": cmd_status, "start": cmd_start, "stop": cmd_stop}[args.command](args)

if __name__ == "__main__":
    main()
