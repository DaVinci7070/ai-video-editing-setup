#!/usr/bin/env python3
"""Storyboard MCP server (stdio, stdlib only).

storyboard_show opens a local review page (127.0.0.1, random port) in the
default browser. storyboard_wait_feedback blocks until the user presses
"Absenden" and returns his ratings and comments. Every storyboard and its
feedback are saved as JSON in <projectDir>/storyboards/.
"""
import datetime
import html
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "storyboard-template.html")
DEFAULT_DIR = os.path.expanduser("~/Movies/AI Editing")
PROTOCOL = "2025-06-18"
PORT = int(os.environ.get("STORYBOARD_PORT", "7431"))
INDEX = os.path.join(HERE, "sessions.json")

sessions = {}
server = None
lock = threading.Lock()


def log(*a):
    print("[storyboard]", *a, file=sys.stderr, flush=True)


def normalize(sb):
    """Accept both field spellings (timecode/time, summary/description, palette/colors)."""
    sb = dict(sb)
    sb.setdefault("format", "9:16")
    fonts = []
    for i, f in enumerate(sb.get("fonts", [])):
        if isinstance(f, str):
            f = {"name": f}
        f = dict(f)
        f.setdefault("id", "f%d" % (i + 1))
        f.setdefault("css", "'%s'" % f["name"])
        f.setdefault("sample", "THIS WAVE BROKE ME")
        f.setdefault("role", "")
        fonts.append(f)
    sb["fonts"] = fonts
    colors = []
    for i, c in enumerate(sb.get("colors") or sb.get("palette") or []):
        if isinstance(c, str):
            c = {"hex": c, "name": c}
        c = dict(c)
        c.setdefault("id", "c%d" % (i + 1))
        c.setdefault("name", c.get("hex", ""))
        c.setdefault("role", "")
        colors.append(c)
    sb["colors"] = colors
    scenes = []
    for i, s in enumerate(sb.get("scenes", [])):
        s = dict(s)
        s.setdefault("id", "s%d" % (i + 1))
        s.setdefault("time", s.get("timecode", ""))
        s.setdefault("beat", s.get("title") or s.get("label") or "Szene %d" % (i + 1))
        s.setdefault("description", s.get("summary", ""))
        variants = []
        for j, v in enumerate(s.get("variants", [])):
            v = dict(v)
            v.setdefault("id", "%s%s" % (s["id"], chr(97 + j)))
            v.setdefault("label", "Variante %s" % chr(65 + j))
            v.setdefault("how", v.get("motion", ""))
            v.setdefault("anim", "fade")
            v.setdefault("lines", [v.get("text", v["label"])])
            if v.get("colors") and not v.get("color"):
                v["color"] = v["colors"][0]
                v.setdefault("accent", v["colors"][1] if len(v["colors"]) > 1 else v["colors"][0])
            v.setdefault("color", "#FFFFFF")
            if "font" in v and not v["font"].strip().startswith("'"):
                v["font"] = "'%s'" % v["font"]
            v.setdefault("font", "'Archivo Black'")
            variants.append(v)
        s["variants"] = variants
        scenes.append(s)
    sb["scenes"] = scenes
    return sb


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:50] or "storyboard"


def save(sess):
    os.makedirs(os.path.dirname(sess["file"]), exist_ok=True)
    with open(sess["file"], "w") as f:
        json.dump({"storyboard": sess["raw"], "feedback": sess["feedback"]}, f, indent=2, ensure_ascii=False)


# Sessions live on disk (index: sessionId -> JSON file), so a restarted server
# or a second instance on the same port still knows them.
def read_index():
    try:
        with open(INDEX) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def register(sid, path):
    with lock:
        idx = read_index()
        idx[sid] = path
        with open(INDEX, "w") as f:
            json.dump(idx, f, indent=2)


def get_session(sid):
    if sid in sessions:
        return sessions[sid]
    path = read_index().get(sid)
    if not path or not os.path.isfile(path):
        return None
    with open(path) as f:
        d = json.load(f)
    sessions[sid] = {"sb": normalize(d["storyboard"]), "raw": d["storyboard"], "feedback": d.get("feedback"), "file": path}
    return sessions[sid]


def stored_feedback(sess):
    try:
        with open(sess["file"]) as f:
            return json.load(f).get("feedback")
    except (OSError, ValueError):
        return None


def page(sid):
    sess = sessions[sid]
    sb = json.loads(json.dumps(sess["sb"]))
    faces = []
    for f in sb["fonts"]:
        if f.get("file"):
            faces.append("@font-face{font-family:'%s';src:url('/s/%s/font/%s')}" % (f["name"], sid, f["id"]))
    for s in sb["scenes"]:
        if s.get("thumbnail"):
            s["thumbUrl"] = "/s/%s/thumb/%s" % (sid, s["id"])
    data = json.dumps(sb, ensure_ascii=False).replace("</", "<\\/")
    with open(TEMPLATE) as f:
        body = f.read()
    return """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Storyboard: %s</title>
<link href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@3.19.0/dist/tabler-icons.min.css" rel="stylesheet">
<style>
:root{--text-primary:#F1EFE8;--text-secondary:#B4B2A9;--text-muted:#888780;--border:rgba(255,255,255,.14);--surface-1:#2C2C2A;--surface-2:#222220;--text-success:#97C459;--text-danger:#F09595;--text-accent:#85B7EB;--radius:8px}
body{margin:0;background:#161615;color:var(--text-primary);font-family:system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:16px}
button{background:transparent;color:var(--text-primary);border:.5px solid rgba(255,255,255,.3);border-radius:8px;padding:8px 12px;cursor:pointer;font:inherit}
button:hover{background:var(--surface-1)}
textarea{background:#1c1c1b;color:var(--text-primary);border:.5px solid var(--border);border-radius:8px;padding:8px}
%s
</style>
<script>
window.STORYBOARD_DATA = %s;
window.sbSubmit = function (data, text) {
  return fetch('/s/%s/feedback', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({data: data, text: text})})
    .then(function (r) { if (!r.ok) throw new Error(r.status); document.getElementById('sb-send').textContent = 'An Claude gesendet'; });
};
</script></head><body><main>%s</main></body></html>""" % (html.escape(sb.get("title", "")), "".join(faces), data, sid, body)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="text/html; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def parts(self):
        p = self.path.split("?")[0].strip("/").split("/")
        if len(p) < 2 or p[0] != "s" or not get_session(p[1]):
            return None
        return p

    def send_file(self, path):
        if not path or not os.path.isfile(path):
            return self.send(404, "not found", "text/plain")
        with open(path, "rb") as f:
            self.send(200, f.read(), mimetypes.guess_type(path)[0] or "application/octet-stream")

    def do_GET(self):
        p = self.parts()
        if not p:
            return self.send(404, "not found", "text/plain")
        sess = sessions[p[1]]
        if len(p) == 2:
            return self.send(200, page(p[1]))
        if len(p) == 4 and p[2] == "thumb":
            s = next((s for s in sess["sb"]["scenes"] if s["id"] == p[3]), None)
            return self.send_file(s and s.get("thumbnail"))
        if len(p) == 4 and p[2] == "font":
            f = next((f for f in sess["sb"]["fonts"] if f["id"] == p[3]), None)
            return self.send_file(f and f.get("file"))
        if len(p) == 3 and p[2] == "storyboard.json":
            return self.send(200, json.dumps(sess["sb"]), "application/json")
        self.send(404, "not found", "text/plain")

    def do_POST(self):
        p = self.parts()
        if not p or len(p) != 3 or p[2] != "feedback":
            return self.send(404, "not found", "text/plain")
        try:
            payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return self.send(400, "bad json", "text/plain")
        sess = sessions[p[1]]
        data = payload.get("data") or {}
        fb = {
            "submittedAt": datetime.datetime.now().isoformat(timespec="seconds"),
            "ratings": data.get("ratings", {}),
            "comments": data.get("comments", {}),
            "text": payload.get("text", ""),
        }
        sb = sess["sb"]
        fb["picked"] = [k for k, v in fb["ratings"].items() if v == "pick"]
        fb["fontsApproved"] = {f["name"]: fb["ratings"].get(f["id"]) for f in sb["fonts"] if f["id"] in fb["ratings"]}
        fb["paletteApproved"] = {c["hex"]: fb["ratings"].get(c["id"]) for c in sb["colors"] if c["id"] in fb["ratings"]}
        sess["feedback"] = fb
        save(sess)
        log("feedback received", p[1])
        self.send(200, '{"ok":true}', "application/json")


def ensure_server():
    global server
    with lock:
        if server is None:
            try:
                server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
            except OSError:
                # another instance already serves this port; it reads the same session files
                log("port", PORT, "in use, reusing it")
                server = False
                return PORT
            threading.Thread(target=server.serve_forever, daemon=True).start()
            log("listening on", PORT)
    return PORT


def tool_show(args):
    raw = args.get("storyboard")
    if isinstance(raw, str):
        raw = json.loads(raw)
    if not isinstance(raw, dict) or not raw.get("scenes"):
        raise ValueError("storyboard needs at least a title and scenes")
    sb = normalize(raw)
    sid = uuid.uuid4().hex[:10]
    base = args.get("projectDir") or DEFAULT_DIR
    name = "%s-%s.json" % (datetime.date.today().isoformat(), slug(sb.get("title", "")))
    sess = {"sb": sb, "raw": raw, "feedback": None, "file": os.path.join(base, "storyboards", name)}
    sessions[sid] = sess
    save(sess)
    register(sid, sess["file"])
    url = "http://127.0.0.1:%d/s/%s" % (ensure_server(), sid)
    if args.get("open", True):
        subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"sessionId": sid, "url": url, "savedTo": sess["file"],
            "next": "Call storyboard_wait_feedback with this sessionId. The user reviews in the browser and presses Absenden."}


def tool_wait(args):
    sess = get_session(args.get("sessionId", ""))
    if not sess:
        raise ValueError("unknown sessionId")
    ensure_server()
    deadline = time.time() + max(1, min(int(args.get("timeoutSeconds", 45)), 600))
    while True:
        fb = stored_feedback(sess)
        if fb:
            return {"status": "received", "feedback": fb, "savedTo": sess["file"]}
        if time.time() >= deadline:
            return {"status": "waiting", "message": "No feedback yet. Call storyboard_wait_feedback again to keep waiting."}
        time.sleep(1)


TOOLS = [
    {
        "name": "storyboard_show",
        "description": "Opens a storyboard for the user in the browser (local page, 127.0.0.1) with font samples, colour swatches and 2-3 design variants per scene as 9:16 previews. He rates each variant (Like / Nein / Nehmen), comments per scene and presses Absenden. Returns sessionId and url; then call storyboard_wait_feedback. "
                       "storyboard: {title, format ('9:16'|'16:9'), summary, fonts:[{name, sample, role, file?}], colors (or palette):[{name, hex, role} | hex], "
                       "scenes:[{id, time (or timecode), beat, description (or summary), bg?, thumbnail? (absolute path to a still frame), sfx?, "
                       "variants:[{id, label, description, font, color, accent?, plate?, size (px in a ~200px wide preview), y (percent from top), anim ('pop'|'slide'|'fade'|'wipe'|'punch'), lines:[text, *accented words*], how (how it is built: Concat title_add / HyperFrames ...), previewHtml?}]}]}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "storyboard": {"type": "object", "description": "The storyboard, shape as described above."},
                "projectDir": {"type": "string", "description": "Folder to save storyboards/<date>-<title>.json in (the Concat project folder). Defaults to ~/Movies/AI Editing."},
                "open": {"type": "boolean", "description": "Open the page in the default browser (default true)."},
            },
            "required": ["storyboard"],
        },
        "annotations": {"title": "Show storyboard", "readOnlyHint": False, "destructiveHint": False, "openWorldHint": False},
    },
    {
        "name": "storyboard_wait_feedback",
        "description": "Waits until the user presses Absenden on the storyboard page and returns their feedback: ratings per id ('like'|'dis'|'pick'), picked variant ids, comments per scene id and 'global', fontsApproved, paletteApproved, plus a readable text summary. Waits at most timeoutSeconds (default 45; keep it under 60 because MCP clients time out longer calls); on timeout returns status 'waiting', so call it again in a loop until status is 'received'.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sessionId": {"type": "string"},
                "timeoutSeconds": {"type": "integer", "minimum": 1, "maximum": 600},
            },
            "required": ["sessionId"],
        },
        "annotations": {"title": "Wait for storyboard feedback", "readOnlyHint": True, "openWorldHint": False},
    },
]
HANDLERS = {"storyboard_show": tool_show, "storyboard_wait_feedback": tool_wait}


def reply(mid, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": mid}
    if error:
        msg["error"] = error
    else:
        msg["result"] = result
    out_lock.acquire()
    try:
        sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    finally:
        out_lock.release()


out_lock = threading.Lock()


def handle(msg):
    mid, method = msg.get("id"), msg.get("method")
    if mid is None:
        return
    if method == "initialize":
        return reply(mid, {"protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL),
                           "capabilities": {"tools": {"listChanged": False}},
                           "serverInfo": {"name": "storyboard", "version": "1.0.0"},
                           "instructions": "Show the user a storyboard before cutting in the editor: storyboard_show, then storyboard_wait_feedback, then apply the picked variants."})
    if method == "ping":
        return reply(mid, {})
    if method == "tools/list":
        return reply(mid, {"tools": TOOLS, "ttlMs": 0, "cacheScope": "private"})
    if method == "tools/call":
        p = msg.get("params", {})
        fn = HANDLERS.get(p.get("name"))
        if not fn:
            return reply(mid, error={"code": -32602, "message": "unknown tool"})
        try:
            res = fn(p.get("arguments") or {})
            return reply(mid, {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}], "structuredContent": res, "isError": False})
        except Exception as e:
            return reply(mid, {"content": [{"type": "text", "text": "Error: %s" % e}], "isError": True})
    reply(mid, error={"code": -32601, "message": "method not found"})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        # wait_feedback blocks, so every call gets its own thread
        threading.Thread(target=handle, args=(msg,), daemon=True).start()


if __name__ == "__main__":
    main()
