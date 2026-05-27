"""
Lumina Lume GNoME Screener - Local API Proxy
Forwards requests to Materials Project API, bypassing browser CORS restrictions.

Config: edit config.json to store your API key permanently.
Run:    python proxy.py
Open:   http://localhost:8181
"""
import json
import os
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler

try:
    import requests as req_lib
    HAS_REQUESTS = True
except ImportError:
    import urllib.request
    HAS_REQUESTS = False

API_BASE   = "https://api.materialsproject.org"
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
STRIP_PARAMS = {"fields", "_fields"}

# ── Config helpers ────────────────────────────────────────────
def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_config(data):
    cfg = load_config()
    cfg.update(data)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

# Load key once at startup — proxy injects it when browser sends none
_cfg = load_config()
CONFIG_API_KEY = _cfg.get("mp_api_key", "")

class ProxyHandler(SimpleHTTPRequestHandler):

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "X-API-KEY, x-api-key, Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/api-proxy/"):
            self._handle_proxy()
        elif self.path == "/api-config":
            self._send_json({"has_key": bool(CONFIG_API_KEY)})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/save-config":
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)
            try:
                data = json.loads(body)
                key  = data.get("mp_api_key", "").strip()
                if key:
                    save_config({"mp_api_key": key})
                    global CONFIG_API_KEY
                    CONFIG_API_KEY = key
                    self._send_json({"ok": True})
                else:
                    self._send_json({"ok": False, "error": "empty key"}, 400)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 400)
        else:
            self._send_json({"error": "not found"}, 404)

    def _handle_proxy(self):
        api_path = self.path[len("/api-proxy"):]

        # Parse and clean query params
        parsed   = urllib.parse.urlparse(api_path)
        qs_pairs = urllib.parse.parse_qsl(parsed.query)
        qs_clean = [(k, v) for k, v in qs_pairs if k not in STRIP_PARAMS]
        clean_qs = urllib.parse.urlencode(qs_clean)
        clean_path = urllib.parse.urlunparse(parsed._replace(query=clean_qs))
        api_url  = API_BASE + clean_path

        # Browser key takes priority; fall back to config.json key
        api_key = (
            self.headers.get("X-API-KEY", "")
            or self.headers.get("x-api-key", "")
            or CONFIG_API_KEY
        )
        if not api_key:
            self._send_json({"error": "No API key. Enter it in the screener or add it to config.json"}, 401)
            return

        try:
            if HAS_REQUESTS:
                resp = req_lib.get(
                    api_url,
                    headers={
                        "x-api-key":  api_key,
                        "Accept":     "application/json",
                        "User-Agent": "LuminaLume-GNoME-Screener/1.0",
                    },
                    timeout=30,
                )
                self.send_response(resp.status_code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(resp.content)
            else:
                request = urllib.request.Request(
                    api_url,
                    headers={
                        "x-api-key":  api_key,
                        "Accept":     "application/json",
                        "User-Agent": "LuminaLume-GNoME-Screener/1.0",
                    }
                )
                with urllib.request.urlopen(request, timeout=30) as r:
                    data = r.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(data)

        except Exception as e:
            code = getattr(e, "status_code", None) or getattr(e, "code", 500)
            self._send_json({"error": str(e)}, code if isinstance(code, int) else 500)

    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        path = args[0] if args else ""
        if "/api-proxy/" in path:
            print(f"  [proxy] {args[0]} -> {args[1]}")
        elif path in ("/save-config", "/api-config"):
            print(f"  [config] {path}")
        else:
            super().log_message(fmt, *args)

if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    has_key = bool(CONFIG_API_KEY)
    port = 8181
    print("  LUMINA LUME - GNoME Screener")
    print("  -----------------------------")
    print(f"  http://localhost:{port}")
    print(f"  API key: {'stored in config.json' if has_key else 'not configured (enter in browser)'}")
    print("  Ctrl+C to stop\n")
    HTTPServer(("", port), ProxyHandler).serve_forever()
