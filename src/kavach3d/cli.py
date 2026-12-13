from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .detector import analyze_scam_risk
from .economics import simulate_revenue_model
from .server import run_server


def load_dotenv(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        trimmed = line.strip()
        if not trimmed or trimmed.startswith("#") or "=" not in trimmed:
            continue
        key, value = trimmed.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value


def main(argv: list[str] | None = None) -> int:
    load_dotenv(Path(".env"))
    parser = argparse.ArgumentParser(description="Kavach3D AI CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    s = sub.add_parser("scan", help="Analyze an SMS, WhatsApp message, call transcript, or UPI link")
    s.add_argument("text", help="Message, URL, or call script to analyze")
    s.add_argument("--channel", default="whatsapp")

    e = sub.add_parser("economics", help="Simulate monthly INR B2C + Merchant + B2B profits")
    e.add_argument("--families", type=int, default=12000)
    e.add_argument("--merchants", type=int, default=2500)

    srv = sub.add_parser("serve", help="Start the 3D Interactive Web App")
    srv.add_argument("--port", type=int, default=8070)

    args = parser.parse_args(argv)
    if args.command == "scan":
        print(json.dumps(analyze_scam_risk(args.text, channel=args.channel), indent=2))
        return 0
    if args.command == "economics":
        print(json.dumps(simulate_revenue_model(family_subscribers=args.families, merchant_shops=args.merchants), indent=2))
        return 0
    if args.command == "serve":
        web_dir = Path(__file__).resolve().parents[2] / "web"
        run_server(web_dir=web_dir, port=args.port)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
