"""Draw every chart and write README.md from the two data files.

    data/snapshot.json  the data catalog, written on the PC by tools/collect.py
    data/public.json    calendar, repos, releases, BTC prices, written by
                        tools/fetch_public.py (runs on GitHub every day)

This step never reads the research repository, so what you can see in those
two files is all the profile can show.

    python tools/render.py
"""
import json
import os
import re
from datetime import date
from urllib.parse import quote

import charts
import charts_data
from svgkit import THEMES, esc, en

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

s = json.load(open(os.path.join(ROOT, "data", "snapshot.json"), encoding="utf-8"))
p = json.load(open(os.path.join(ROOT, "data", "public.json"), encoding="utf-8"))
_live = os.path.join(ROOT, "data", "live.json")       # {"gist": id} once the server reports
LIVE_GIST = json.load(open(_live, encoding="utf-8"))["gist"] if os.path.exists(_live) else ""
USER = p.get("user", s["user"])
os.makedirs(ASSETS, exist_ok=True)

# ---- edit here: the short texts that change by hand ---------------------------
INTRO = ("I build and run systematic trading strategies on Bitcoin perpetuals. "
         "Most of my time goes into the setup behind them: market data, backtests, "
         "paper runs and the bots that trade live.")

ABOUT = [
    "I have only ever traded crypto perpetuals, and only Bitcoin. I started out by hand. "
    "Over the years more and more of it turned into code, and today it is all systematic.",
    "The setup runs on my own machines and servers. There is a data store with checked "
    "price history, a backtest engine that charges the real costs of the venue I trade on, "
    "and paper runs where a strategy has to hold up before it gets any money. Ideas that "
    "only work with perfect fills, or only in one stretch of history, go to the archive.",
]

HOW = [
    "Data first. Every tape is deduplicated, on one time zone and graded before I use it.",
    "Costs at the real venue price, and a parity check between backtest and live bot.",
    "Paper before money. The verdict comes after a fixed number of trades.",
    "The holdout is set before the run and not moved afterwards.",
]

APPS = {   # name -> (what it is, what it is built with)
    "Telo": ("Terminal cockpit for running several coding agents side by side.",
             "Tauri · Rust · JavaScript"),
    "NNT": ("Order flow terminal for crypto futures and spot.",
            "Rust · egui · wgpu"),
    "Multicharts": ("Charting and backtesting platform, crypto first.",
                    "Tauri · React · Python"),
}

STACK = [("Python", "3776AB", "python"), ("Rust", "B7410E", "rust"),
         ("TypeScript", "3178C6", "typescript"), ("React", "087EA4", "react"),
         ("Tauri", "24C8DB", "tauri"), ("DuckDB", "FFC107", "duckdb"),
         ("Linux", "333333", "linux")]
# -------------------------------------------------------------------------------

days = [(date.fromisoformat(d), c) for d, c in p["contributions"]]
active = sum(1 for _, c in days if c)
contribs = sum(c for _, c in days)
streak = cur = 0
for _, c in days:
    cur = cur + 1 if c else 0
    streak = max(streak, cur)
n_inst = len(s["instruments"])
tapes = s["tapes"]
ga = sum(1 for t in tapes if t["grade"] == "A")
gbb = sum(1 for t in tapes if t["grade"] == "B")
gcc = sum(1 for t in tapes if t["grade"] == "C")
first_year = int(min(v["first"] for v in s["instruments"].values())[:4])
years = date.today().year - first_year
sess = p["btc_session"]
sess_days = len({b[0][:10] for b in sess})


def write(name, fn):
    for t in THEMES:
        open(os.path.join(ASSETS, f"{name}-{t['name']}.svg"), "w",
             encoding="utf-8").write(fn(t))


TILES = [
    (en(s["total_gb"]), "GB of data", "checked and catalogued"),
    (en(s["total_files"]), "files", f"in {s['n_folders']} folders"),
    (en(n_inst), "instruments", "5-minute bars, kept current"),
    (str(years), "years of history", f"oldest bar {first_year}"),
    (en(contribs), "contributions", "last 365 days"),
]

apps = [(r["app"], APPS[r["app"]][0], APPS[r["app"]][1], r["tag"], r["date"])
        for r in p.get("releases", []) if r["app"] in APPS]

write("stats", lambda t: charts.stats_bar(t, TILES))
if apps:
    write("apps", lambda t: charts.apps(t, apps))
write("city", lambda t: charts_data.data_city(t, s["folders"]))
write("quality", lambda t: charts_data.quality_grid(t, tapes))
write("planet", lambda t: charts.planet(t, s["instruments"], years))
write("profile", lambda t: charts.market_profile(t, sess, days=sess_days))
write("calendar", lambda t: charts.calendar(
    t, days, "A year of work",
    "Contributions over the last 365 days. Private repos count as numbers, "
    "their content stays private."))
write("curve", lambda t: charts.price_curve(
    t, p["btc_curve"], "BTC since " + p["btc_curve"][0][0][:4],
    "Daily closes, every fifth day, log scale. Context for the charts above, "
    "not a result."))

# stale assets from earlier layouts (none today, but keep the folder honest)
keep = {"stats", "apps", "city", "quality", "planet", "profile", "calendar", "curve"}
for f in os.listdir(ASSETS):
    if f.rsplit("-", 1)[0] not in keep:
        os.remove(os.path.join(ASSETS, f))


def img(name, alt):
    return ("img", name, alt)


BLOCKS = [
    ("h1c", "Etienne"),
    ("pc", INTRO),
    ("badges", [
        f"https://img.shields.io/github/followers/{USER}?style=for-the-badge&logo=github&label=followers",
        f"https://img.shields.io/badge/market_data-{int(s['total_gb'])}_GB-FF6A00?style=for-the-badge&logo=databricks",
        f"https://img.shields.io/badge/instruments-{n_inst}-1f6feb?style=for-the-badge&logo=bitcoin",
    ]),
    img("stats", f"{en(s['total_gb'])} GB, {en(s['total_files'])} files, "
                 f"{n_inst} instruments, {years} years of history, "
                 f"{en(contribs)} contributions in the last 365 days"),
]
if LIVE_GIST:
    raw = f"https://gist.githubusercontent.com/{USER}/{LIVE_GIST}/raw/"
    BLOCKS += [
        ("h2", "Live"),
        ("badges", ["https://img.shields.io/endpoint?style=for-the-badge&url="
                    + quote(raw + f, safe="") for f in
                    ("live.json", "paper.json", "health.json", "uptime.json", "heartbeat.json")]),
        ("sub", "Reported by the trading server itself every 15 minutes. Counts only: "
                "no strategy names, symbols or amounts ever leave it."),
    ]
BLOCKS += [
    ("h2", "About"),
    *[("p", x) for x in ABOUT],
]
if apps:
    BLOCKS += [
        ("h2", "Apps"),
        img("apps", "Telo, NNT and Multicharts with their latest release, private apps"),
        ("p", "Private tools I build for my own work. Each app needs a login, and the "
              "source code is private."),
    ]
BLOCKS += [
    ("h2", "The data"),
    ("p", "Every backtest is only as good as the data under it, so I keep a catalog of "
          "all of it. Each folder is listed, and each price tape goes through twelve checks "
          "and gets a grade."),
    img("city", "Isometric city with one tower per data folder, height by size"),
    img("quality", "Grid of all price tapes against twelve data checks, with grades"),
    ("p", f"{ga} of {len(tapes)} tapes have grade A, {gbb} grade B and {gcc} grade C. "
          "A flagged cell is a known issue that the backtest takes into account."),
    img("planet", "Rotating sphere with one point per instrument in the data store"),
    ("h2", "Markets"),
    img("profile", f"Volume at price for BTCUSDT over the last {sess_days} days, "
                   "with point of control and value area"),
    img("curve", "BTCUSDT daily closes since "
                 + p["btc_curve"][0][0][:4] + " on a log scale"),
    ("h2", "How I work"),
    ("ul", HOW),
    ("h2", "Activity"),
    img("calendar", "Calendar of contributions over the last 365 days"),
    ("h2", "Stack"),
    ("badges", [f"https://img.shields.io/badge/{nm}-{col}?style=flat-square&logo={logo}"
                f"&logoColor=white" for nm, col, logo in STACK]),
    ("sub", f"Updated every day by a GitHub Action (last run {p['fetched']}). "
            f"Data catalog as of {s['catalog_date']}. Every chart is a hand-rolled SVG, "
            "light and dark, built by tools/render.py."),
]


def inline_html(text):
    """GitHub does not parse Markdown inside a raw HTML block, so centred
    paragraphs have to carry real tags instead of ** and []()."""
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text.replace("  \n", "<br/>\n")


def md_of(blocks):
    o = []
    for b in blocks:
        k = b[0]
        if k == "h1c":
            o.append(f'<h1 align="center">{inline_html(b[1])}</h1>')
        elif k == "pc":
            o.append(f'<p align="center">{inline_html(b[1])}</p>')
        elif k == "h2":
            o.append(f"## {b[1]}")
        elif k == "p":
            o.append(b[1])
        elif k == "ul":
            o.append("\n".join("- " + x for x in b[1]))
        elif k == "sub":
            o.append(f'<p align="center"><sub>{inline_html(b[1])}</sub></p>')
        elif k == "badges":
            o.append('<p align="center">\n'
                     + "\n".join(f'<img alt="" src="{u}"/>' for u in b[1]) + "\n</p>")
        elif k == "img":
            name, alt = b[1], b[2]
            o.append(f'<p align="center"><picture>'
                     f'<source media="(prefers-color-scheme: dark)" '
                     f'srcset="./assets/{name}-dark.svg"/>'
                     f'<source media="(prefers-color-scheme: light)" '
                     f'srcset="./assets/{name}-light.svg"/>'
                     f'<img alt="{esc(alt)}" src="./assets/{name}-light.svg" width="100%"/>'
                     f"</picture></p>")
    return "\n\n".join(o) + "\n"


open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(md_of(BLOCKS))

# --- machine-readable companions --------------------------------------------
facts = {
    "user": USER, "updated": p["fetched"], "catalog_date": s["catalog_date"],
    "data_gb": s["total_gb"], "data_files": s["total_files"], "data_folders": s["n_folders"],
    "instruments": n_inst, "bars_5m": s["bars_total"], "history_years": years,
    "tapes_graded": len(tapes), "tapes_grade_a": ga, "tapes_grade_b": gbb,
    "tapes_grade_c": gcc,
    "contributions_365d": contribs, "active_days_365d": active, "longest_streak_days": streak,
    "families": sorted({f["family"] for f in s["folders"]}),
    "apps": p.get("releases", []),
    "repos": p["repos"],
}
json.dump(facts, open(os.path.join(ROOT, "data", "profile.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)

open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(f"""# {USER}

> Etienne. Systematic trading on Bitcoin perpetuals.
> Based in Germany.

Research setup: {en(s['total_gb'])} GB of checked market data in {s['n_folders']} folders
and {en(s['total_files'])} files, {n_inst} instruments in 5-minute bars, {years} years of
history. {len(tapes)} price tapes are graded against twelve data checks
({ga} A, {gbb} B, {gcc} C). The research code is private. The public repos carry the
installers and update feeds of private desktop apps; each needs a login.

## Data
- [profile.json](./data/profile.json): the numbers on this profile
- [snapshot.json](./data/snapshot.json): data catalog numbers behind the charts
- [public.json](./data/public.json): calendar, repos, releases and BTC prices

## Apps
""" + "\n".join(f"- [{r['app']}](https://github.com/{USER}/{r['repo']}): "
                f"{APPS[r['app']][0]} Latest {r['tag']} ({r['date']})."
                for r in p.get("releases", []) if r["app"] in APPS) + "\n")

open(os.path.join(ROOT, "AGENTS.md"), "w", encoding="utf-8").write(f"""# AGENTS.md

This repo builds the GitHub profile of `{USER}`. It holds no research code.

## Layout
- `data/snapshot.json`: data catalog numbers. Anonymised: folders appear as a
  family, never by name; tapes as instrument plus timeframe.
- `data/public.json`: contribution calendar, repos, app releases, BTC prices.
- `tools/collect.py`: writes the snapshot from the private research repo.
  Needs `QUANT_ROOT`. The only step that reads anything private. Runs on the PC.
- `tools/fetch_public.py`: writes `public.json` from public sources. Runs daily
  on GitHub (`.github/workflows/refresh.yml`).
- `tools/render.py`: draws `assets/*.svg` and writes `README.md`. Reads only
  the two data files. The hand-written texts sit at its top.
- `tools/svgkit.py`, `charts.py`, `charts_data.py`: themes and the charts.

## Rules
- Never name a data vendor or exchange as a data source, in any chart, alt text or commit.
- No other businesses or side companies on this profile. It is about trading and research only.
- Nothing about the servers: no IP, hostname, provider, unit or service name, path.
  The live badges carry counts and fixed words only (see the server's github_status.py).
- No strategy names, symbols traded, sizes, amounts, accounts or venues.
- Every chart twice: `-light.svg` and `-dark.svg`, embedded with `<picture>`.
- No JavaScript in SVG, GitHub does not run it. Animate with SMIL and CSS.
- Price charts carry the note that they show market data, not performance.

## Rebuild
```
python tools/fetch_public.py                         # public part
QUANT_ROOT=/path/to/research python tools/collect.py  # data catalog, PC only
python tools/render.py
```
""")

sizes = sum(os.path.getsize(os.path.join(ASSETS, f)) for f in os.listdir(ASSETS))
print(f"{len(os.listdir(ASSETS))} SVGs, {sizes / 1024:.0f} KB")
print("README.md, llms.txt, AGENTS.md, data/profile.json written")
print(f"{s['total_gb']:,.0f} GB · {len(tapes)} tapes ({ga}A/{gbb}B/{gcc}C) · "
      f"{contribs} contributions · {active} active days · streak {streak}")
