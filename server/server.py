#!/usr/bin/env python3
"""Natural writing as a small HTTP service. Standard library only.

  GET  /health
  GET  /voices
  POST /draft   {"brief": "...", "voice": "support-team", "n": 2}
  POST /check   {"draft": "...", "source": "..."}

Every request except /health needs "Authorization: Bearer $SERVICE_TOKEN". See docs/deploy.md.
"""
import hmac
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/natural-writing/scripts"))
import check  # noqa: E402
import draft  # noqa: E402

TOKEN = os.environ.get("SERVICE_TOKEN", "")
VOICES = Path(os.environ.get("VOICES_DIR", ROOT / "voices"))
VIA = os.environ.get("NATURAL_WRITING_VIA", "api")
MAX_BODY, MAX_DRAFTS = 200_000, 4
SLOTS = threading.BoundedSemaphore(int(os.environ.get("MAX_CONCURRENT", "8")))


class Bad(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


def voice_names():
    return sorted(p.name for p in VOICES.iterdir() if p.is_dir() and p.name[0] != ".") if VOICES.is_dir() else []


def text(body, key, required=True):
    v = body.get(key)
    if v is None and not required:
        return None
    if not isinstance(v, str) or not v.strip():
        raise Bad(400, f'"{key}" must be non-empty text')
    return v


def do_draft(body):
    brief, name, n = text(body, "brief"), text(body, "voice", False), body.get("n", 2)
    if type(n) is not int or not 1 <= n <= MAX_DRAFTS:
        raise Bad(400, f'"n" must be a whole number from 1 to {MAX_DRAFTS}')
    # Only listed names are accepted, so a request can't reach outside the voices folder.
    if name and name not in voice_names():
        raise Bad(404, "no such voice")
    if VIA == "base" and not name:
        raise Bad(400, 'a base model needs a "voice"')
    voice = draft.samples(str(VOICES / name), draft.LIMIT[VIA == "base"]) if name else []
    if not SLOTS.acquire(blocking=False):
        raise Bad(429, "busy, try again shortly")
    try:
        drafts, errors = draft.make_drafts(brief, n, VIA, None, voice)
    finally:
        SLOTS.release()
    for e in errors:
        print("model error:", e, file=sys.stderr, flush=True)
    if not drafts:
        raise Bad(502, "the model provider returned no drafts; see the service log")
    return {"drafts": [{"text": d, **report(d, brief)} for d in drafts], "failed": len(errors)}


def report(d, source):
    added, missing = check.compare(d, source)
    return {"added": added, "missing": missing, "places_to_look": check.tells(d)}


def do_check(body):
    d, source = text(body, "draft"), text(body, "source", False)
    return report(d, source) if source else {"places_to_look": check.tells(d)}


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def reply(self, status, data):
        out = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def handle_one(self, method):
        start, status = time.time(), 200
        try:
            if (method, self.path) == ("GET", "/health"):
                return self.reply(200, {"ok": True})
            sent = self.headers.get("Authorization", "").encode()
            if TOKEN and not hmac.compare_digest(sent, f"Bearer {TOKEN}".encode()):
                raise Bad(401, "missing or wrong token")
            if (method, self.path) == ("GET", "/voices"):
                return self.reply(200, {"voices": voice_names()})
            action = {"/draft": do_draft, "/check": do_check}.get(self.path) if method == "POST" else None
            if not action:
                raise Bad(404, "not found")
            size = self.headers.get("Content-Length", "")
            if not re.fullmatch(r"\d{1,12}", size):
                raise Bad(411, "send a Content-Length")
            if int(size) > MAX_BODY:
                raise Bad(413, f"body is over {MAX_BODY} bytes")
            try:
                body = json.loads(self.rfile.read(int(size)))
            except ValueError:
                raise Bad(400, "body is not valid JSON") from None
            if not isinstance(body, dict):
                raise Bad(400, "body must be a JSON object")
            self.reply(200, action(body))
        except Bad as e:
            status = e.status
            self.close_connection = True
            self.reply(status, {"error": e.message})
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            status = 499
        except Exception as e:
            status = 500
            print("error:", repr(e), file=sys.stderr, flush=True)
            self.reply(500, {"error": "internal error"})
        finally:
            # Paths and timings only: briefs and drafts are never logged.
            if self.path != "/health":
                print(f"{method} {self.path[:80]} {status} {time.time() - start:.1f}s", flush=True)

    def do_GET(self):
        self.handle_one("GET")

    def do_POST(self):
        self.handle_one("POST")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8080"))
    if not TOKEN and host not in ("127.0.0.1", "localhost", "::1"):
        sys.exit("Set SERVICE_TOKEN before listening on a network address.")
    if VIA not in ("api", "base"):
        sys.exit("NATURAL_WRITING_VIA must be api or base")
    print(f"listening on {host}:{port}, via {VIA}, voices: {', '.join(voice_names()) or 'none'}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
