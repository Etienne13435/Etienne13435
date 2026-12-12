"""Collect everything the profile shows that is public anyway into data/public.json.

This is the part that runs on GitHub every day (.github/workflows/refresh.yml):
the contribution calendar, followers, public repos, the latest release of each
desktop app, and a public BTC price series for the two market charts. It never
needs the private research repository.

If one source fails, the previous value for that key is kept, so a flaky API
leaves yesterday's chart in place instead of an empty one.

    python tools/fetch_public.py
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "public.json")
USER = os.environ.get("GITHUB_USER", "Etienne13435")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
UA = {"User-Agent": "profile-generator"}

APPS = [
    ("Telo", "telo-releases"),
    ("NNT", "nnt-releases"),
    ("Multicharts", "multicharts-releases"),
]


def _market_url():
    """The price endpoint is not written into this public file (the profile does not
    name data sources). GitHub passes it as the MARKET_KLINES_URL secret; locally it
    sits in the git-ignored tools/mapping.local.json under "market_klines"."""
    url = os.environ.get("MARKET_KLINES_URL", "")
    loc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mapping.local.json")
    if not url and os.path.exists(loc):
        url = json.load(open(loc, encoding="utf-8")).get("market_klines", "")
    return url


MARKET = _market_url()


def get(url, data=None, headers=None):
    h = dict(UA)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def gh(path):
    h = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return json.loads(get("https://api.github.com" + path, headers=h))


def contributions():
    """Last 365 days. GraphQL when a token is around, the public page otherwise.
    Private contributions are counted because the account shows them publicly."""
    if TOKEN:
        q = ('query{user(login:"%s"){contributionsCollection{contributionCalendar'
             '{weeks{contributionDays{date contributionCount}}}}}}' % USER)
        body = json.dumps({"query": q}).encode()
        r = json.loads(get("https://api.github.com/graphql", body,
                           {"Authorization": "Bearer " + TOKEN,
                            "Content-Type": "application/json"}))
        weeks = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = [[d["date"], d["contributionCount"]] for w in weeks for d in w["contributionDays"]]
    else:
        html = get(f"https://github.com/users/{USER}/contributions")
        cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)"[^>]*id="([^"]+)"', html)
        tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html))
        days = []
        for d, cid in cells:
            m = re.match(r"(\d+) contribution", tips.get(cid, ""))
            days.append([d, int(m.group(1)) if m else 0])
    days.sort()
    if len(days) < 300:
        raise ValueError(f"calendar looks wrong: {len(days)} days")
    return days[-365:]


def followers():
    return gh(f"/users/{USER}")["followers"]


def repos():
    data = gh(f"/users/{USER}/repos?per_page=100&type=owner")
    return [{"name": r["name"], "desc": r["description"] or "",
             "stars": r["stargazers_count"], "fork": bool(r["fork"])}
            for r in sorted(data, key=lambda r: (-r["stargazers_count"], r["name"]))]


def releases(previous=()):
    """Latest release per app. An app whose repo is private or unreachable keeps
    its last known entry instead of freezing the others."""
    prev = {r["app"]: r for r in previous}
    out = []
    for name, repo in APPS:
        try:
            r = gh(f"/repos/{USER}/{repo}/releases/latest")
            out.append({"app": name, "repo": repo, "tag": r["tag_name"],
                        "date": r["published_at"][:10]})
        except Exception:                                   # noqa: BLE001
            if name in prev:
                out.append(prev[name])
    if not out:
        raise RuntimeError("no release reachable")
    return out


def klines(interval, start_ms, end_ms=None):
    if not MARKET:
        raise RuntimeError("MARKET_KLINES_URL not set")
    rows, cur = [], start_ms
    while True:
        url = f"{MARKET}?symbol=BTCUSDT&interval={interval}&limit=1000&startTime={cur}"
        if end_ms:
            url += f"&endTime={end_ms}"
        batch = json.loads(get(url))
        if not batch:
            break
        rows += batch
        if len(batch) < 1000:
            break
        cur = batch[-1][0] + 1
    return rows


def ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


def btc_curve(step=5):
    """Daily closes since 2019, every fifth day plus the last one."""
    start = int(datetime(2019, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
    d = [[ts(r[0]).strftime("%Y-%m-%d"), float(r[4])] for r in klines("1d", start)]
    return [d[i] for i in range(0, len(d), step)] + [d[-1]]


def btc_session(days=3):
    """The last `days` full UTC days of 5-minute bars, for the market profile."""
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    start = today - timedelta(days=days)
    rows = klines("5m", int(start.timestamp() * 1000), int(today.timestamp() * 1000) - 1)
    return [[ts(r[0]).strftime("%Y-%m-%d %H:%M"), float(r[1]), float(r[2]), float(r[3]),
             float(r[4]), float(r[5])] for r in rows]


def main():
    old = {}
    if os.path.exists(OUT):
        old = json.load(open(OUT, encoding="utf-8"))
    out = dict(old)
    failed = []
    for key, fn in (("contributions", contributions), ("followers", followers),
                    ("repos", repos), ("releases", lambda: releases(old.get("releases", []))),
                    ("btc_curve", btc_curve), ("btc_session", btc_session)):
        try:
            out[key] = fn()
        except Exception as e:                      # keep yesterday's value
            # type only: Action logs are public and an error text could carry a source URL
            failed.append(f"{key}: {type(e).__name__}")
    out["user"] = USER
    out["fetched"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    for f in failed:
        print("kept previous value ->", f, file=sys.stderr)
    missing = [k for k in ("contributions", "repos", "btc_curve", "btc_session") if k not in out]
    if missing:
        sys.exit("no value at all for: " + ", ".join(missing))
    print(f"{len(out['contributions'])} days, {sum(c for _, c in out['contributions'])} "
          f"contributions, {len(out.get('releases', []))} app releases, "
          f"{len(out['btc_session'])} 5m bars -> {OUT}")


if __name__ == "__main__":
    main()
