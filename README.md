# Fearless Series Prep

A League of Legends draft desk for pre-match series preparation.

Coaches spend a lot of the week in spreadsheets: who the opponent keeps picking, what they ban, and which champions disappear once a Fearless series moves past game 2. This desk puts those counts on one screen, with the sample size beside every rate, and then lets you plan games 1 through 5 while champions picked earlier stay locked.

The public demo loads an invented sample. The clubs are Harbor Lanterns, Ridge Wardens, Millstone Five, and Cedar Circuit. Those drafts and results are not GRID match data.

![Opponent tendencies on the sample fixture](docs/screenshots/desktop.png)

![Series board with Fearless lockouts](docs/screenshots/board-section.png)

## What it does

- Shows an opponent's most picked champions, the champions they ban, and the champions banned against them.
- Keeps the evidence visible: "picked Ahri in 4 of 9 games", not a bare percentage.
- Filters by side, patch, and game number, including game 3 or later.
- Compares game 1 picks with game 3 and later, when a Fearless pool starts to thin.
- Adds first-tower and first-dragon counts as supporting context for the draft.
- Runs a series board in the professional pick/ban order. Blue usually bans first, and some 2026 feeds start with red, so the board can switch which side makes the first ban.
- Locks a champion for later games once either team has picked it in a completed earlier game.
- Lists priority picks that are still available for the team selected in the scout panel.
- Saves the planned series as a local JSON file.

## Run it

Python 3.11 or newer is enough for the page and the tests.

```bash
python3 -m fearless_series_prep serve --port 8765
```

Open http://127.0.0.1:8765/

## Use the official GRID data locally

GRID data is optional for the hackathon, and it is not included here. The starter repository is proprietary and licensed only for building, testing, demonstrating, and submitting a hackathon project. Do not commit those files, or a scout pack derived from them, to this repository.

1. Clone the starter next to this project, not inside it:

```bash
git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git
cd stl-hackathon-2026-grid-starter
git sparse-checkout set lol meta
```

2. Build a local scout pack. Reading the compressed feeds needs Python 3.14, the `zstandard` package, or the `zstd` command.

```bash
STL_DATA_DIR=../stl-hackathon-2026-grid-starter python3 -m fearless_series_prep build --out local-data/scout-pack.json
```

3. In the page, choose **Open a local scout pack** and select `local-data/scout-pack.json`. The file stays in the browser. It is not uploaded.

The loader keeps League of Legends games that GRID marked valid and finished, and that have a full 20-action draft. Invalid sessions are skipped.

## Tests

```bash
python3 -m unittest discover -s tests -v
node --test tests/engine.test.js
```

## Architecture

- `fearless_series_prep/grid_loader.py` streams local GRID JSON Lines feeds and writes a scout pack under `local-data/`, which git ignores.
- `fearless_series_prep/draft.py` checks the 20-action order and Fearless lockouts.
- `fearless_series_prep/analyze.py` counts picks, bans, and early objectives, and keeps the denominator on each row.
- `web/` is a static page. `web/engine.js` repeats the draft rules and tendency counts in the browser, so the demo works without a server-side model.
- `web/data/sample-drafts.json` is the invented public fixture.

## JetBrains tools

The project was inspected with PyCharm 2025.3 (Community), build PY-253.28294.336. The `.idea` folder is committed as project evidence. JetBrains Air and Junie were not used.

## Data and marks

League of Legends and champion names belong to Riot Games. This project is not endorsed by Riot Games. Match data from GRID, when used, stays under the hackathon data license.

## License

MIT. Copyright 2026 Aariah Nash.
