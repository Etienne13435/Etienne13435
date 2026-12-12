# AGENTS.md

This repo builds the GitHub profile of `Etienne13435`. It holds no research code.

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
