import os, tempfile, pathlib
os.environ["JARVIS_DB"] = ":memory:"
import jarvis

def fake(*steps):
    it = iter(steps)
    return lambda history: {"content": [next(it)]}
use = lambda n, **a: {"type": "tool_use", "id": "t1", "name": n, "input": a}
say = {"type": "text", "text": "done"}

h = [{"role": "user", "content": "x"}]
assert jarvis.run(h, fake(use("add", kind="task", text="call bank"), say)) == "done"
item = jarvis.list_items()[0]
jarvis.run(h, fake(use("delete", id=item["id"]), say), ask=lambda *a: False)
assert len(jarvis.list_items()) == 1, "declined delete must not delete"
jarvis.run(h, fake(use("delete", id=item["id"]), say), ask=lambda *a: True)
assert jarvis.list_items() == []
assert jarvis.execute("add", {"kind": "reminder", "text": "x"})[1], "reminder needs a time"
d = pathlib.Path(tempfile.mkdtemp()); (d / "n.md").write_text("Wifi router is in the hall")
jarvis.FILES = d
assert jarvis.search_files("router")[0]["file"] == "n.md"
print("all checks passed")
