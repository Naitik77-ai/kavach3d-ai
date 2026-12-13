from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.kavach3d.server import make_handler


class TestKavach3DServer(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(root / "web"))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_ui_and_api_endpoints(self) -> None:
        base = f"http://127.0.0.1:{self.port}"
        with urllib.request.urlopen(f"{base}/") as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn(b"Kavach3D AI", resp.read())

        with urllib.request.urlopen(f"{base}/api/scenarios") as resp:
            sc = json.loads(resp.read().decode("utf-8"))
            self.assertIn("digital_arrest", sc["scenarios"])

        req = urllib.request.Request(
            f"{base}/api/scan",
            data=json.dumps({
                "text": "Enter your UPI PIN to receive cashback upi://pay?pa=scam@okaxis&am=5000",
                "channel": "upi_qr",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["verdict"], "CRITICAL_SCAM")


if __name__ == "__main__":
    unittest.main()
