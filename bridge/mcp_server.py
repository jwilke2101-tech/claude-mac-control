#!/usr/bin/env python3
"""Minimal MCP server (stdio) that lets Claude see and control a Mac through a local agent app.

Standard library only. It forwards tool calls to a local HTTP API (see docs/local-api.md)
listening on 127.0.0.1. Every request carries a token read from a file only you can read.

Environment:
  MACAGENT_PORT        default 8470
  MACAGENT_TOKEN_FILE  default ~/.macagent/agent.token
"""
import base64
import http.client
import json
import os
import sys
from pathlib import Path

PORT = int(os.environ.get("MACAGENT_PORT", "8470"))
TOKEN_FILE = Path(os.environ.get("MACAGENT_TOKEN_FILE", Path.home() / ".macagent" / "agent.token"))
last = {"w": 1280, "h": 800}  # size of the last screenshot, used to normalise coordinates


def call(method, path, body=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
    c.request(method, path, body=json.dumps(body) if body is not None else None,
              headers={"X-Agent-Token": TOKEN_FILE.read_text().strip(), "X-Actor": "claude",
                       "Content-Type": "application/json"})
    r = c.getresponse()
    return r.status, r.read(), r


def norm(x, y):
    """Screenshot pixels -> 0..1, so the agent app can map them to any display size."""
    return {"x": max(0, min(1, x / last["w"])), "y": max(0, min(1, y / last["h"]))}


def shot():
    st, data, r = call("GET", "/screen?w=1280&q=0.6")
    if st != 200:
        return [{"type": "text", "text": f"Error {st}: {data.decode(errors='replace')}"}], True
    last["w"], last["h"] = int(r.getheader("X-Img-W")), int(r.getheader("X-Img-H"))
    return [{"type": "image", "data": base64.b64encode(data).decode(), "mimeType": "image/jpeg"},
            {"type": "text", "text": f"Screenshot {last['w']}x{last['h']} px. Click coordinates are pixels of this image."}], False


def act(path, body):
    if "x" in body and "y" in body:
        body = {**body, **norm(body["x"], body["y"])}
    if "x1" in body:
        p1, p2 = norm(body["x1"], body["y1"]), norm(body["x2"], body["y2"])
        body = {"x1": p1["x"], "y1": p1["y"], "x2": p2["x"], "y2": p2["y"]}
    st, data, _ = call("POST", path, body)
    ok = st == 200
    return [{"type": "text", "text": "ok" if ok else f"Error {st}: {data.decode(errors='replace')}"}], not ok


def schema(**props):
    return {"type": "object",
            "properties": {n: {k: v for k, v in p.items() if k != "optional"} for n, p in props.items()},
            "required": [n for n, p in props.items() if not p.get("optional")]}


NUM = {"type": "number"}
TOOLS = {
    "screenshot": ("Look at the current screen. Call first and after every action.", schema(), lambda a: shot()),
    "screen_info": ("Screen size, mouse position, permissions, whether control is paused.", schema(),
                    lambda a: ([{"type": "text", "text": call("GET", "/info")[1].decode()}], False)),
    "mouse_move": ("Move the visible pointer to (x,y) in screenshot pixels.", schema(x=NUM, y=NUM), lambda a: act("/move", a)),
    "click": ("Left click at (x,y) in screenshot pixels.", schema(x=NUM, y=NUM), lambda a: act("/click", a)),
    "double_click": ("Double click at (x,y).", schema(x=NUM, y=NUM), lambda a: act("/doubleclick", a)),
    "right_click": ("Right click at (x,y).", schema(x=NUM, y=NUM), lambda a: act("/rightclick", a)),
    "drag": ("Drag from (x1,y1) to (x2,y2).", schema(x1=NUM, y1=NUM, x2=NUM, y2=NUM), lambda a: act("/drag", a)),
    "scroll": ("Scroll at (x,y); dy>0 scrolls down, dx>0 right (pixels).",
               schema(x=NUM, y=NUM, dy=NUM, dx={"type": "number", "optional": True}), lambda a: act("/scroll", a)),
    "type_text": ("Type text at the current caret.", schema(text={"type": "string"}), lambda a: act("/type", a)),
    "press_key": ("Press a key with optional modifiers, e.g. key='c', mods=['cmd']. "
                  "Names: return, tab, escape, space, delete, left, right, up, down.",
                  schema(key={"type": "string"}, mods={"type": "array", "items": {"type": "string"}, "optional": True}),
                  lambda a: act("/key", a)),
}


def handle(m):
    meth = m.get("method")
    if meth == "initialize":
        return {"protocolVersion": m["params"].get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "macagent", "version": "1.0"}}
    if meth == "tools/list":
        return {"tools": [{"name": n, "description": d, "inputSchema": s} for n, (d, s, _) in TOOLS.items()]}
    if meth == "tools/call":
        name, args = m["params"]["name"], m["params"].get("arguments") or {}
        try:
            content, err = TOOLS[name][2](args)
        except Exception as e:  # app not running, token missing, unknown tool
            content, err = [{"type": "text", "text": f"Mac agent unreachable or error: {e}"}], True
        return {"content": content, "isError": err}
    if meth == "ping":
        return {}
    return None


def main():
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if "id" not in m:  # notifications need no answer
            continue
        res = handle(m)
        out = {"jsonrpc": "2.0", "id": m["id"]}
        if res is None:
            out["error"] = {"code": -32601, "message": "method not found"}
        else:
            out["result"] = res
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
