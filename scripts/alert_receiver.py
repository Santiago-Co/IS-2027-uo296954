#!/usr/bin/env python3
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
LOG_FILE = "/var/log/servicedesk/alerts.log"
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            for a in payload.get("alerts", []):
                line = (f"{datetime.now().isoformat(timespec='seconds')} "
                        f"[{a.get('status', '?').upper()}] "
                        f"{a['labels'].get('alertname')} "
                        f"severity={a['labels'].get('severity')} "
                        f"inicio={a.get('startsAt', '')[:19]} "
                        f"- {a.get('annotations', {}).get('summary', '')}")
                print(line, flush=True)
                f.write(line + "\n")
        self.send_response(200)
        self.end_headers()
    def log_message(self, *args):
        pass
if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 5001), Handler).serve_forever()
