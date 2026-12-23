"""The trials service. Do not change this file.

GET /trials?condition=<condition>  recruiting trials for one of the four conditions
GET /health                        health check
"""

import json
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PORT = 8090
TRIALS = json.loads(Path(__file__).with_name("trials.json").read_text(encoding="utf-8"))
CONDITIONS = sorted({trial["topic"] for trial in TRIALS})

SLOW_SECONDS = (4, 15)
FAIL_RATE = 0.25
HANG_RATE = 0.10
HANG_SECONDS = 90


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/health":
            self.reply(200, {"status": "ok"})
        elif url.path == "/trials":
            self.trials(parse_qs(url.query).get("condition", [""])[0].strip().lower())
        else:
            self.reply(404, {"error": "not found"})

    def trials(self, condition: str) -> None:
        if condition not in CONDITIONS:
            self.reply(400, {"error": "unknown condition", "conditions": CONDITIONS})
            return
        roll = random.random()
        if roll < HANG_RATE:
            time.sleep(HANG_SECONDS)
        else:
            time.sleep(random.uniform(*SLOW_SECONDS))
        if roll < HANG_RATE + FAIL_RATE:
            self.reply(503, {"error": "trials registry is unavailable"})
            return
        found = [trial for trial in TRIALS if trial["topic"] == condition]
        self.reply(200, {"condition": condition, "count": len(found), "trials": found})

    def reply(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    print(f"trials service on :{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
