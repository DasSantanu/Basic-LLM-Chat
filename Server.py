"""
Basic LLM Chat Server
---------------------
A lightweight HTTP server that connects to the Anthropic Claude API
and serves a beautiful chat UI. No frameworks needed — pure stdlib + anthropic SDK.

Run:
    python server.py

Then open: http://localhost:5000
"""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

try:
    import anthropic
except ImportError:
    print("❌  Missing 'anthropic' package. Run:  pip install anthropic")
    raise

# ── Configuration ─────────────────────────────────────────────────────────────

API_KEY   = os.environ.get("ANTHROPIC_API_KEY", "")   # set in .env or export in terminal
MODEL     = "claude-3-5-haiku-20241022"               # fast & affordable
MAX_TOKENS = 1024
PORT      = 5000

SYSTEM_PROMPT = """You are a helpful, concise, and friendly AI assistant.
Answer clearly and accurately. Use markdown formatting when helpful (code blocks, lists, bold).
Keep responses focused and avoid unnecessary padding."""

# ── In-memory conversation store ──────────────────────────────────────────────
# Each session_id maps to a list of {"role": ..., "content": ...} messages.
sessions: dict[str, list] = {}

# ── Anthropic client ──────────────────────────────────────────────────────────

def get_client() -> anthropic.Anthropic:
    if not API_KEY:
        raise ValueError(
            "ANTHROPIC_API_KEY is not set.\n"
            "  → Add it to a .env file or run:  export ANTHROPIC_API_KEY=sk-ant-..."
        )
    return anthropic.Anthropic(api_key=API_KEY)


def chat(session_id: str, user_message: str) -> str:
    client = get_client()

    # Init session
    if session_id not in sessions:
        sessions[session_id] = []

    sessions[session_id].append({"role": "user", "content": user_message})

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=sessions[session_id],
    )

    assistant_text = response.content[0].text
    sessions[session_id].append({"role": "assistant", "content": assistant_text})

    return assistant_text


def reset_session(session_id: str):
    sessions.pop(session_id, None)


# ── HTTP Handler ──────────────────────────────────────────────────────────────

class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        ts = time.strftime("%H:%M:%S")
        print(f"  [{ts}]  {fmt % args}")

    # ── Routing ──

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._serve_file("index.html", "text/html")
        else:
            self._json(404, {"error": "Not found"})

    def do_POST(self):
        body = self._read_body()

        if self.path == "/api/chat":
            self._handle_chat(body)
        elif self.path == "/api/reset":
            self._handle_reset(body)
        else:
            self._json(404, {"error": "Not found"})

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    # ── Route handlers ──

    def _handle_chat(self, body: dict):
        message    = (body.get("message") or "").strip()
        session_id = body.get("session_id") or "default"

        if not message:
            self._json(400, {"error": "Empty message."})
            return

        try:
            reply = chat(session_id, message)
            history = sessions.get(session_id, [])
            self._json(200, {
                "reply": reply,
                "session_id": session_id,
                "turn": len([m for m in history if m["role"] == "user"]),
            })
        except ValueError as e:
            self._json(500, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": f"API error: {e}"})

    def _handle_reset(self, body: dict):
        session_id = body.get("session_id") or "default"
        reset_session(session_id)
        self._json(200, {"ok": True, "message": "Conversation cleared."})

    # ── Helpers ──

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            return json.loads(raw)
        except Exception:
            return {}

    def _serve_file(self, filename: str, content_type: str):
        path = Path(__file__).parent / filename
        if not path.exists():
            self._json(404, {"error": f"{filename} not found."})
            return
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status: int, payload: dict):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Load .env if present
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    print("\n" + "═" * 50)
    print("  🤖  Basic LLM Chat")
    print("═" * 50)
    print(f"  Model   : {MODEL}")
    print(f"  URL     : http://localhost:{PORT}")
    print(f"  API Key : {'✅ set' if API_KEY else '❌ NOT SET — add to .env'}")
    print("  Stop    : Ctrl+C")
    print("═" * 50 + "\n")

    server = HTTPServer(("", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑  Server stopped.")