"""Hourly: if the server has not refreshed the live-status gist for an hour, say so.

The server can not report its own death, so the badges would otherwise keep saying
"running" after it stopped. This reads the gist's heartbeat (t.json) and, when it is
older than STALE seconds, overwrites the badge files with "offline". The server's
next run puts them back. Needs GIST_TOKEN (fine-grained, Gists: read and write only).

    python tools/stale_guard.py
"""
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STALE = 3600
BADGES = {"live.json": "live engines", "health.json": "health checks",
          "paper.json": "paper engines", "uptime.json": "server uptime",
          "heartbeat.json": "last heartbeat"}


def main():
    gist = json.load(open(os.path.join(ROOT, "data", "live.json"), encoding="utf-8"))["gist"]
    token = os.environ.get("GIST_TOKEN", "")
    h = {"Accept": "application/vnd.github+json", "User-Agent": "profile-generator"}
    if token:
        h["Authorization"] = "Bearer " + token
    g = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://api.github.com/gists/" + gist, headers=h), timeout=30).read())
    try:
        t = json.loads(g["files"]["t.json"]["content"])["t"]
    except Exception:                                   # noqa: BLE001
        t = 0
    age = time.time() - t
    if age <= STALE:
        print(f"fresh: last heartbeat {age / 60:.0f} min ago")
        return 0
    if json.loads(g["files"]["live.json"]["content"]).get("message") == "offline":
        print(f"already marked offline ({age / 3600:.1f} h)")
        return 0
    if not token:
        sys.exit("stale, but no GIST_TOKEN to mark it")
    files = {name: {"content": json.dumps({"schemaVersion": 1, "label": label,
                                           "message": "offline", "color": "6e7681",
                                           "cacheSeconds": 300})}
             for name, label in BADGES.items()}
    urllib.request.urlopen(urllib.request.Request(
        "https://api.github.com/gists/" + gist, data=json.dumps({"files": files}).encode(),
        method="PATCH", headers={**h, "Content-Type": "application/json"}), timeout=30).read()
    print(f"stale for {age / 3600:.1f} h -> marked offline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
