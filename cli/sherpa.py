#!/usr/bin/env python3
import argparse
import json
import sys
import requests

API_BASE = "http://localhost:8000"


def get_status(args):
    try:
        res = requests.get(f"{API_BASE}/api/diagnostics", timeout=3)
        res.raise_for_status()
        data = res.json()
        print("\n=== Workspace Status ===")
        services = data.get("services", {})
        if isinstance(services, list):
            for svc in services:
                name = svc.get("name", "unknown")
                port = svc.get("port", "")
                status = svc.get("status", "unknown")
                print(f"  [{status:^4}] {name:<12} :{port}")
        elif isinstance(services, dict):
            for name, info in services.items():
                port = info.get("port", "") if isinstance(info, dict) else ""
                status = info.get("status", "--") if isinstance(info, dict) else info
                print(f"  [{status:^4}] {name:<12} :{port}")
        else:
            print(json.dumps(data, indent=2))
        print()
    except requests.exceptions.ConnectionError:
        print(f"\nBackend not running on {API_BASE}. Start: cd backend && python3 backend_api.py\n")
    except Exception as e:
        print(f"Error fetching status: {e}")


def start_service(args):
    try:
        res = requests.post(f"{API_BASE}/api/services/{args.service}/start", timeout=5)
        res.raise_for_status()
        print(res.json().get("message", f"Started {args.service}"))
    except Exception as e:
        print(f"Failed to start {args.service}: {e}")


def stop_service(args):
    try:
        res = requests.post(f"{API_BASE}/api/services/{args.service}/stop", timeout=5)
        res.raise_for_status()
        print(res.json().get("message", f"Stopped {args.service}"))
    except Exception as e:
        print(f"Failed to stop {args.service}: {e}")


def get_logs(args):
    try:
        params = {}
        if args.lines:
            params["limit"] = args.lines

        res = requests.get(f"{API_BASE}/api/logs", params=params, timeout=5)
        res.raise_for_status()
        data = res.json()

        logs = data.get("logs", [])

        # Client-side filtering
        if args.level:
            target_level = args.level.upper()
            logs = [l for l in logs if l.get("level", "").upper() == target_level]

        if args.source:
            target_src = args.source.lower()
            logs = [l for l in logs if (l.get("source") or "").lower() == target_src]

        if args.lines and len(logs) > args.lines:
            logs = logs[-args.lines:]

        if not logs:
            print("\nNo log entries found matching criteria.\n")
            return

        if args.json:
            print(json.dumps(logs, indent=2))
            return

        print(f"\n=== System Logs ({len(logs)} entries) ===")
        for entry in logs:
            ts = entry.get("timestamp", "N/A")
            lvl = (entry.get("level") or "INFO").upper()
            src = entry.get("source") or "system"
            msg = entry.get("message", "")
            print(f"[{ts}] [{lvl:^5}] [{src}] {msg}")
        print()

    except requests.exceptions.ConnectionError:
        print(f"Error: Backend API is offline on {API_BASE}.")
        sys.exit(1)
    except Exception as e:
        print(f"Error retrieving logs: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="sherpa",
        description="Share-Tool Dashboard Workspace CLI"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Status
    p_status = subparsers.add_parser("status", help="Display service runtime status")
    p_status.set_defaults(func=get_status)

    # Start
    p_start = subparsers.add_parser("start", help="Start a specified workspace service")
    p_start.add_argument("service", choices=["frontend", "backend", "studio"], help="Target service")
    p_start.set_defaults(func=start_service)

    # Stop
    p_stop = subparsers.add_parser("stop", help="Stop a specified workspace service")
    p_stop.add_argument("service", choices=["frontend", "backend", "studio"], help="Target service")
    p_stop.set_defaults(func=stop_service)

    # Logs
    p_logs = subparsers.add_parser("logs", help="Fetch and filter runtime logs")
    p_logs.add_argument("-n", "--lines", type=int, default=50, help="Number of log entries to return (default: 50)")
    p_logs.add_argument("-l", "--level", choices=["DEBUG", "INFO", "WARN", "WARNING", "ERROR"], type=str.upper, help="Filter entries by severity level")
    p_logs.add_argument("-s", "--source", type=str, help="Filter entries by component/service source")
    p_logs.add_argument("--json", action="store_true", help="Output raw JSON array")
    p_logs.set_defaults(func=get_logs)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
