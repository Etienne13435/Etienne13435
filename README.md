<h1 align="center">Etienne</h1>

<p align="center">I build and run systematic trading strategies on Bitcoin perpetuals. Most of my time goes into the setup behind them: market data, backtests, paper runs and the bots that trade live.</p>

<p align="center">
<img alt="" src="https://img.shields.io/github/followers/Etienne13435?style=for-the-badge&logo=github&label=followers"/>
<img alt="" src="https://img.shields.io/badge/market_data-773_GB-FF6A00?style=for-the-badge&logo=databricks"/>
<img alt="" src="https://img.shields.io/badge/instruments-31-1f6feb?style=for-the-badge&logo=bitcoin"/>
</p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/stats-light.svg"/><img alt="774 GB, 962,332 files, 31 instruments, 16 years of history, 5,496 contributions in the last 365 days" src="./assets/stats-light.svg" width="100%"/></picture></p>

## Live

<p align="center">
<img alt="" src="https://img.shields.io/endpoint?style=for-the-badge&url=https%3A%2F%2Fgist.githubusercontent.com%2FEtienne13435%2F5be8c412cdff8ae88d851c3a8499594d%2Fraw%2Flive.json"/>
<img alt="" src="https://img.shields.io/endpoint?style=for-the-badge&url=https%3A%2F%2Fgist.githubusercontent.com%2FEtienne13435%2F5be8c412cdff8ae88d851c3a8499594d%2Fraw%2Fpaper.json"/>
<img alt="" src="https://img.shields.io/endpoint?style=for-the-badge&url=https%3A%2F%2Fgist.githubusercontent.com%2FEtienne13435%2F5be8c412cdff8ae88d851c3a8499594d%2Fraw%2Fhealth.json"/>
<img alt="" src="https://img.shields.io/endpoint?style=for-the-badge&url=https%3A%2F%2Fgist.githubusercontent.com%2FEtienne13435%2F5be8c412cdff8ae88d851c3a8499594d%2Fraw%2Fuptime.json"/>
<img alt="" src="https://img.shields.io/endpoint?style=for-the-badge&url=https%3A%2F%2Fgist.githubusercontent.com%2FEtienne13435%2F5be8c412cdff8ae88d851c3a8499594d%2Fraw%2Fheartbeat.json"/>
</p>

<p align="center"><sub>Reported by the trading server itself every 15 minutes. Counts only: no strategy names, symbols or amounts ever leave it.</sub></p>

## About

I have only ever traded crypto perpetuals, and only Bitcoin. I started out by hand. Over the years more and more of it turned into code, and today it is all systematic.

The setup runs on my own machines and servers. There is a data store with checked price history, a backtest engine that charges the real costs of the venue I trade on, and paper runs where a strategy has to hold up before it gets any money. Ideas that only work with perfect fills, or only in one stretch of history, go to the archive.

## Apps

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/apps-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/apps-light.svg"/><img alt="Telo, NNT and Multicharts with their latest release, private apps" src="./assets/apps-light.svg" width="100%"/></picture></p>

Private tools I build for my own work. Each app needs a login, and the source code is private.

## The data

Every backtest is only as good as the data under it, so I keep a catalog of all of it. Each folder is listed, and each price tape goes through twelve checks and gets a grade.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/city-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/city-light.svg"/><img alt="Isometric city with one tower per data folder, height by size" src="./assets/city-light.svg" width="100%"/></picture></p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/quality-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/quality-light.svg"/><img alt="Grid of all price tapes against twelve data checks, with grades" src="./assets/quality-light.svg" width="100%"/></picture></p>

63 of 84 tapes have grade A, 17 grade B and 4 grade C. A flagged cell is a known issue that the backtest takes into account.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/planet-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/planet-light.svg"/><img alt="Rotating sphere with one point per instrument in the data store" src="./assets/planet-light.svg" width="100%"/></picture></p>

## Markets

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/profile-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/profile-light.svg"/><img alt="Volume at price for BTCUSDT over the last 3 days, with point of control and value area" src="./assets/profile-light.svg" width="100%"/></picture></p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/curve-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/curve-light.svg"/><img alt="BTCUSDT daily closes since 2019 on a log scale" src="./assets/curve-light.svg" width="100%"/></picture></p>

## How I work

- Data first. Every tape is deduplicated, on one time zone and graded before I use it.
- Costs at the real venue price, and a parity check between backtest and live bot.
- Paper before money. The verdict comes after a fixed number of trades.
- The holdout is set before the run and not moved afterwards.

## Activity

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/calendar-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="./assets/calendar-light.svg"/><img alt="Calendar of contributions over the last 365 days" src="./assets/calendar-light.svg" width="100%"/></picture></p>

## Stack

<p align="center">
<img alt="" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/Rust-B7410E?style=flat-square&logo=rust&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/React-087EA4?style=flat-square&logo=react&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/Tauri-24C8DB?style=flat-square&logo=tauri&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/DuckDB-FFC107?style=flat-square&logo=duckdb&logoColor=white"/>
<img alt="" src="https://img.shields.io/badge/Linux-333333?style=flat-square&logo=linux&logoColor=white"/>
</p>

<p align="center"><sub>Updated every day by a GitHub Action (last run 2026-12-12). Data catalog as of 2026-12-12. Every chart is a hand-rolled SVG, light and dark, built by tools/render.py.</sub></p>
