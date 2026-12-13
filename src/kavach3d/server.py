from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

from .detector import SAMPLE_SCENARIOS, analyze_scam_risk
from .economics import simulate_revenue_model


def make_handler(web_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/" or self.path.startswith("/?"):
                body = (web_dir / "index.html").read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if self.path == "/api/scenarios":
                self._send_json(HTTPStatus.OK, {"scenarios": SAMPLE_SCENARIOS})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw.decode("utf-8"))
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON"})
                return

            if self.path == "/api/scan":
                try:
                    res = analyze_scam_risk(
                        text=str(body.get("text", "")),
                        channel=str(body.get("channel", "whatsapp")),
                    )
                    self._send_json(HTTPStatus.OK, res)
                except ValueError as err:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
                return

            if self.path == "/api/economics":
                try:
                    res = simulate_revenue_model(
                        family_subscribers=max(0, int(body.get("family_subscribers", 12000))),
                        family_price_inr=max(0.0, float(body.get("family_price_inr", 99.0))),
                        merchant_shops=max(0, int(body.get("merchant_shops", 2500))),
                        merchant_price_inr=max(0.0, float(body.get("merchant_price_inr", 149.0))),
                        b2b_api_calls_month=max(0, int(body.get("b2b_api_calls_month", 2500000))),
                        monthly_growth_pct=max(0.0, min(60.0, float(body.get("monthly_growth_pct", 18.0)))),
                    )
                    self._send_json(HTTPStatus.OK, res)
                except (TypeError, ValueError) as err:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def log_message(self, format: str, *args) -> None:
            return

    return Handler


def run_server(web_dir: Path, host: str = "127.0.0.1", port: int = 8070) -> None:
    server = ThreadingHTTPServer((host, port), make_handler(web_dir))
    print(f"Kavach3D AI running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
