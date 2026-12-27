#!/usr/bin/env python3
"""Jarvis web server: serves web/ and a JSON API. Standard library only.

    export ANTHROPIC_API_KEY=...
    python3 server/web.py          then open http://localhost:8000
"""
import hmac, json, os, pathlib, threading, uuid
import datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import jarvis

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"
STATIC = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
          "/style.css": ("style.css", "text/css")}
HOST = os.environ.get("JARVIS_HOST", "127.0.0.1")
PORT = int(os.environ.get("JARVIS_PORT", "8000"))
TOKEN = os.environ.get("JARVIS_TOKEN", "")
LOOPBACK = ("127.0.0.1", "localhost")

chat_lock = threading.Lock()   # one conversation turn at a time
history, pending = [], {}
llm = jarvis.llm               # replaced in tests
APPROVAL_SECONDS = 120

def ask(name, args):
    """Block the chat thread until the browser approves or declines."""
    key, wait = uuid.uuid4().hex, {"event": threading.Event(), "ok": False, "name": name, "args": args}
    pending[key] = wait
    wait["event"].wait(APPROVAL_SECONDS)
    pending.pop(key, None)
    return wait["ok"]

def trim():
    """Keep recent turns, cutting only where a user message starts a turn."""
    starts = [i for i, m in enumerate(history) if m["role"] == "user" and isinstance(m["content"], str)]
    if len(starts) > 20:
        del history[:starts[-20]]

def chat(text):
    with chat_lock:
        mark = len(history)
        history.append({"role": "user", "content": text})
        try:
            reply = jarvis.run(history, llm=llm, ask=ask)
        except Exception:
            del history[mark:]
            raise
        trim()
        return reply

def files():
    return sorted(p.name for p in jarvis.FILES.glob("*") if p.is_file())

def safe_file(name):
    name = pathlib.Path(name).name
    if pathlib.Path(name).suffix.lower() not in (".txt", ".md", ".csv"):
        raise ValueError("only .txt, .md and .csv files")
    return jarvis.FILES / name

def pop_due():
    now, due = dt.datetime.now(), []
    for i in jarvis.list_items():
        if i["kind"] == "reminder" and dt.datetime.fromisoformat(i["due"]).replace(tzinfo=None) <= now:
            due.append(i["text"])
            jarvis.delete(i["id"])
    return due

def post(path, body):
    if path == "/api/chat":
        return {"reply": chat(str(body["text"]))}
    if path == "/api/approve":
        wait = pending.get(body["id"])
        if wait:
            wait["ok"] = body["ok"] is True
            wait["event"].set()
        return {}
    if path == "/api/delete":
        return {"result": jarvis.delete(int(body["id"]))}
    if path == "/api/files":
        jarvis.FILES.mkdir(exist_ok=True)
        safe_file(body["name"]).write_text(str(body["text"]), encoding="utf-8")
        return {}
    if path == "/api/due":
        return {"due": pop_due()}
    if path == "/api/clear":
        with chat_lock:
            history.clear()
        return {}
    raise LookupError("not found")

class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, kind="application/json"):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Content-Security-Policy", "default-src 'self'")
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self):
        if TOKEN:
            return hmac.compare_digest(self.headers.get("Authorization", "").encode(), f"Bearer {TOKEN}".encode())
        # No token: accept only local names, which blocks DNS rebinding.
        return self.headers.get("Host", "").split(":")[0] in LOOPBACK

    def do_GET(self):
        if self.path in STATIC:
            name, kind = STATIC[self.path]
            return self.send(200, (WEB / name).read_bytes(), kind)
        if self.path != "/api/state":
            return self.send(404, {"error": "not found"})
        if not self.allowed():
            return self.send(401, {"error": "unauthorised"})
        self.send(200, {"items": jarvis.list_items(), "files": files(),
                        "pending": [{"id": k, "name": v["name"], "args": v["args"]}
                                    for k, v in list(pending.items())]})

    def do_POST(self):
        if not self.allowed():
            return self.send(401, {"error": "unauthorised"})
        # Requiring JSON stops other websites from posting here without a preflight.
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send(415, {"error": "send application/json"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 <= size <= 1_000_000:
                return self.send(413, {"error": "too large"})
            self.send(200, post(self.path, json.loads(self.rfile.read(size))))
        except (ValueError, KeyError, TypeError) as e:
            self.send(400, {"error": str(e)})
        except LookupError as e:
            self.send(404, {"error": str(e)})
        except Exception as e:
            print("error:", repr(e))
            self.send(502, {"error": "request failed, see the server log"})

    def log_message(self, *args):
        pass

def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY first.")
    if HOST not in LOOPBACK and not TOKEN:
        raise SystemExit("Set JARVIS_TOKEN before listening beyond this computer.")
    jarvis.FILES.mkdir(exist_ok=True)
    print(f"Jarvis is on http://localhost:{PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

if __name__ == "__main__":
    main()
