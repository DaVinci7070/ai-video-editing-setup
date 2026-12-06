#!/usr/bin/env python3
"""Stdio MCP adapter for Concat.

Passes every message through to `concat --mcp` unchanged, except tools/list
results, which get the cache fields (ttlMs, cacheScope) Claude Code expects
but Concat 0.2.8 does not send.
"""
import json
import subprocess
import sys
import threading

CONCAT = "/Applications/Concat.app/Contents/MacOS/concat"

child = subprocess.Popen(
    [CONCAT, "--mcp", *sys.argv[1:]],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    bufsize=0,
)

pending_lists = set()
lock = threading.Lock()


def client_to_concat():
    for line in sys.stdin.buffer:
        try:
            msg = json.loads(line)
            if isinstance(msg, dict) and msg.get("method") == "tools/list" and "id" in msg:
                with lock:
                    pending_lists.add(json.dumps(msg["id"]))
        except ValueError:
            pass
        child.stdin.write(line)
        child.stdin.flush()
    child.stdin.close()


def concat_to_client():
    for line in child.stdout:
        try:
            msg = json.loads(line)
            key = json.dumps(msg.get("id")) if isinstance(msg, dict) else None
            with lock:
                hit = key in pending_lists
                pending_lists.discard(key)
            if hit and isinstance(msg.get("result"), dict):
                msg["result"].setdefault("ttlMs", 0)
                msg["result"].setdefault("cacheScope", "private")
                line = (json.dumps(msg) + "\n").encode()
        except ValueError:
            pass
        sys.stdout.buffer.write(line)
        sys.stdout.buffer.flush()


threading.Thread(target=client_to_concat, daemon=True).start()
concat_to_client()
sys.exit(child.wait())
