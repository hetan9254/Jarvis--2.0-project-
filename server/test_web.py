import json, os, pathlib, tempfile, threading, time, urllib.request, urllib.error
os.environ["JARVIS_DB"] = ":memory:"
os.environ["JARVIS_FILES"] = tempfile.mkdtemp()
os.environ.pop("JARVIS_TOKEN", None)
import jarvis, web

srv = web.ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"

def call(path, body=None, headers=None):
    req = urllib.request.Request(base + path, None if body is None else json.dumps(body).encode(),
                                 {"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            raw = r.read()
            return r.status, json.loads(raw) if path.startswith("/api") else raw
    except urllib.error.HTTPError as e:
        return e.code, None

def script(*blocks):
    it = iter(blocks)
    web.llm = lambda h: {"content": [next(it)]}

say = {"type": "text", "text": "done"}
for p in ("/", "/app.js", "/style.css"):
    assert call(p)[0] == 200, p
assert call("/../server/jarvis.py")[0] == 404
assert call("/api/state", headers={"Host": "evil.example"})[0] == 401
assert call("/api/clear", {}, {"Content-Type": "text/plain"})[0] == 415
assert call("/api/files", {"name": "../x.py", "text": "x"})[0] == 400
assert call("/api/files", {"name": "../../n.md", "text": "hi"})[0] == 200
assert call("/api/state")[1]["files"] == ["n.md"]

jarvis.add("note", "keep me")
ident = jarvis.list_items()[0]["id"]
for approve, left in ((False, 1), (True, 0)):
    script({"type": "tool_use", "id": "t", "name": "delete", "input": {"id": ident}}, say)
    out = {}
    t = threading.Thread(target=lambda: out.update(r=call("/api/chat", {"text": "delete it"})))
    t.start()
    for _ in range(100):
        waiting = call("/api/state")[1]["pending"]
        if waiting:
            break
        time.sleep(0.05)
    call("/api/approve", {"id": waiting[0]["id"], "ok": approve})
    t.join(10)
    assert out["r"] == (200, {"reply": "done"})
    assert len(jarvis.list_items()) == left

jarvis.add("reminder", "stretch", "2000-01-01T00:00")
assert call("/api/due", {})[1] == {"due": ["stretch"]}
web.TOKEN = "s3cret"
assert call("/api/state")[0] == 401
assert call("/api/state", headers={"Authorization": "Bearer s3cret"})[0] == 200
srv.shutdown()
print("all web checks passed")
