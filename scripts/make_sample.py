#!/usr/bin/env python3
"""Write the public sample fixture. Teams and results are invented."""

from __future__ import annotations

import json
from pathlib import Path

from fearless_series_prep.draft import DRAFT_ORDER

ROOT = Path(__file__).resolve().parents[1]

CHAMPIONS = [
    "Aatrox", "Ahri", "Akali", "Alistar", "Ambessa", "Annie", "Aphelios", "Ashe",
    "Aurora", "Azir", "Braum", "Caitlyn", "Camille", "Corki", "Draven", "Ezreal",
    "Galio", "Gnar", "Gragas", "Hwei", "Jax", "Jayce", "Jhin", "Jinx", "Kai'Sa",
    "Kalista", "K'Sante", "LeBlanc", "Lee Sin", "Leona", "Lucian", "Lulu",
    "Maokai", "Miss Fortune", "Nautilus", "Neeko", "Nidalee", "Nocturne", "Orianna",
    "Ornn", "Poppy", "Rakan", "Rell", "Renata Glasc", "Renekton", "Rumble",
    "Sejuani", "Senna", "Sivir", "Skarner", "Smolder", "Sylas", "Taliyah",
    "Thresh", "Tristana", "Varus", "Vi", "Viego", "Viktor", "Wukong", "Xayah",
    "Xin Zhao", "Yasuo", "Yone", "Zeri", "Ziggs", "Zyra",
]

# Invented clubs. None of these names are pro teams.
TEAMS = {
    "HL": "Harbor Lanterns",
    "RW": "Ridge Wardens",
    "MF": "Millstone Five",
    "CC": "Cedar Circuit",
}

# Each series is a list of games. A game lists 20 champions in draft-order slots.
# Preferences are written in so the sample has visible tendencies, and Fearless
# lockouts are respected inside each series.
SERIES = [
    {
        "id": "sample-s1",
        "event": "Sample Invitational",
        "patch": "sample-a",
        "blue": "HL",
        "red": "RW",
        "games": [
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "blue",
                "slots": [
                    "Azir", "Kalista", "Rumble", "Ashe", "Vi", "Skarner",
                    "Aurora", "Xin Zhao", "Rell", "K'Sante", "Ahri", "Sejuani",
                    "Nautilus", "Orianna", "Leona", "Jax",
                    "Varus", "Miss Fortune", "Braum", "Renekton",
                ],
            },
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "blue",
                "slots": [
                    "Corki", "Nocturne", "Jayce", "Maokai", "Poppy", "Taliyah",
                    "Yone", "Lee Sin", "Nidalee", "Gnar", "Viktor", "Wukong",
                    "Lucian", "Thresh", "Jhin", "Camille",
                    "Alistar", "Kai'Sa", "Rakan", "Ornn",
                ],
            },
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "red",
                "slots": [
                    "Smolder", "Zeri", "Neeko", "Senna", "Hwei", "Sylas",
                    "Ezreal", "Aphelios", "Lulu", "Sivir", "Tristana", "Jinx",
                    "Draven", "Caitlyn", "Annie", "Akali",
                    "Ziggs", "Galio", "Gragas", "Ambessa",
                ],
            },
        ],
    },
    {
        "id": "sample-s2",
        "event": "Sample Invitational",
        "patch": "sample-a",
        "blue": "RW",
        "red": "HL",
        "games": [
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "red",
                "slots": [
                    "Aurora", "Azir", "Rumble", "Kalista", "Ashe", "Vi",
                    "Skarner", "Xin Zhao", "Ahri", "K'Sante", "Rell", "Sejuani",
                    "Orianna", "Nautilus", "Jax", "Leona",
                    "Miss Fortune", "Varus", "Renekton", "Braum",
                ],
            },
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "red",
                "slots": [
                    "Corki", "Nocturne", "Jayce", "Maokai", "Yone", "Taliyah",
                    "Poppy", "Lee Sin", "Viktor", "Gnar", "Nidalee", "Wukong",
                    "Thresh", "Lucian", "Camille", "Jhin",
                    "Kai'Sa", "Alistar", "Ornn", "Rakan",
                ],
            },
        ],
    },
    {
        "id": "sample-s3",
        "event": "Sample Cup",
        "patch": "sample-b",
        "blue": "HL",
        "red": "MF",
        "games": [
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "blue",
                "slots": [
                    "Azir", "Rumble", "Kalista", "Ashe", "Vi", "Aurora",
                    "Skarner", "Sejuani", "Rell", "K'Sante", "Ahri", "Xin Zhao",
                    "Nautilus", "Leona", "Orianna", "Jax",
                    "Varus", "Miss Fortune", "Braum", "Renekton",
                ],
            },
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "blue",
                "slots": [
                    "Corki", "Jayce", "Nocturne", "Maokai", "Poppy", "Taliyah",
                    "Yone", "Nidalee", "Lee Sin", "Viktor", "Gnar", "Wukong",
                    "Lucian", "Jhin", "Thresh", "Camille",
                    "Alistar", "Rakan", "Kai'Sa", "Ornn",
                ],
            },
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "blue",
                "slots": [
                    "Zeri", "Smolder", "Neeko", "Hwei", "Senna", "Sylas",
                    "Ezreal", "Lulu", "Aphelios", "Tristana", "Sivir", "Jinx",
                    "Caitlyn", "Draven", "Akali", "Annie",
                    "Galio", "Ziggs", "Ambessa", "Gragas",
                ],
            },
        ],
    },
    {
        "id": "sample-s4",
        "event": "Sample Cup",
        "patch": "sample-b",
        "blue": "CC",
        "red": "RW",
        "games": [
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "red",
                "slots": [
                    "Lee Sin", "Azir", "Vi", "Kalista", "Rumble", "Ashe",
                    "Aurora", "Xin Zhao", "Sejuani", "Skarner", "Ahri", "Rell",
                    "Nautilus", "Orianna", "Leona", "Jax",
                    "K'Sante", "Varus", "Braum", "Renekton",
                ],
            },
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "red",
                "slots": [
                    "Nocturne", "Corki", "Maokai", "Jayce", "Taliyah", "Poppy",
                    "Yone", "Viktor", "Wukong", "Gnar", "Nidalee", "Lucian",
                    "Thresh", "Camille", "Jhin", "Alistar",
                    "Miss Fortune", "Kai'Sa", "Ornn", "Rakan",
                ],
            },
        ],
    },
    {
        "id": "sample-s5",
        "event": "Sample Invitational",
        "patch": "sample-a",
        "blue": "MF",
        "red": "HL",
        "games": [
            {
                "winner": "red",
                "firstTower": "blue",
                "firstDrake": "red",
                "slots": [
                    "Kalista", "Azir", "Ashe", "Rumble", "Skarner", "Vi",
                    "Aurora", "Ahri", "Xin Zhao", "Rell", "K'Sante", "Sejuani",
                    "Orianna", "Nautilus", "Jax", "Leona",
                    "Miss Fortune", "Varus", "Renekton", "Braum",
                ],
            },
        ],
    },
    {
        "id": "sample-s6",
        "event": "Sample Cup",
        "patch": "sample-b",
        "blue": "RW",
        "red": "MF",
        "games": [
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "blue",
                "slots": [
                    "Azir", "Vi", "Kalista", "Lee Sin", "Ashe", "Rumble",
                    "Aurora", "Skarner", "Xin Zhao", "Sejuani", "Rell", "Ahri",
                    "Orianna", "Nautilus", "Leona", "Jax",
                    "K'Sante", "Varus", "Renekton", "Braum",
                ],
            },
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "blue",
                "slots": [
                    "Corki", "Nocturne", "Jayce", "Maokai", "Poppy", "Yone",
                    "Taliyah", "Viktor", "Lee Sin", "Gnar", "Wukong", "Nidalee",
                    "Lucian", "Thresh", "Camille", "Jhin",
                    "Kai'Sa", "Alistar", "Rakan", "Ornn",
                ],
            },
            {
                "winner": "blue",
                "firstTower": "blue",
                "firstDrake": "red",
                "slots": [
                    "Smolder", "Zeri", "Senna", "Neeko", "Sylas", "Hwei",
                    "Ezreal", "Aphelios", "Sivir", "Lulu", "Jinx", "Tristana",
                    "Draven", "Caitlyn", "Annie", "Akali",
                    "Ziggs", "Galio", "Gragas", "Ambessa",
                ],
            },
            {
                "winner": "red",
                "firstTower": "red",
                "firstDrake": "red",
                "slots": [
                    "Zyra", "Viego", "Xayah", "Renata Glasc", "LeBlanc", "Yasuo",
                    "Nautilus", "Jax", "Orianna", "Leona", "Camille", "Thresh",
                    "Senna", "Aatrox", "Miss Fortune", "Akali",
                    "Poppy", "Maokai", "Jayce", "Annie",
                ],
            },
        ],
    },
]


def side_team(series, side):
    key = series[side]
    return {"id": key, "name": TEAMS[key], "side": side}


def build() -> dict:
    games = []
    for series in SERIES:
        for number, game in enumerate(series["games"], start=1):
            if len(game["slots"]) != 20:
                raise SystemExit(f"{series['id']} game {number} has {len(game['slots'])} slots")
            draft = []
            for (sequence, kind, side), champion in zip(DRAFT_ORDER, game["slots"], strict=True):
                team_key = series[side]
                draft.append(
                    {
                        "sequence": sequence,
                        "kind": kind,
                        "side": side,
                        "teamId": team_key,
                        "champion": champion,
                    }
                )
            teams = [side_team(series, "blue"), side_team(series, "red")]
            winner_side = game["winner"]
            winner = next(team for team in teams if team["side"] == winner_side)
            games.append(
                {
                    "seriesId": series["id"],
                    "gameId": f"{series['id']}-g{number}",
                    "gameNumber": number,
                    "patch": series["patch"],
                    "event": series["event"],
                    "teams": teams,
                    "winnerSide": winner_side,
                    "winnerTeamId": winner["id"],
                    "draft": draft,
                    "firstTower": {
                        "teamId": series[game["firstTower"]],
                        "side": game["firstTower"],
                        "seconds": 840,
                    },
                    "firstDrake": {
                        "teamId": series[game["firstDrake"]],
                        "side": game["firstDrake"],
                        "seconds": 360,
                        "drake": "Sample",
                    },
                }
            )
    return {
        "schema": "fearless-series-prep-pack/v1",
        "source": "sample-fixture",
        "label": "Sample fixture. These clubs, drafts, and results are invented for the public demo. They are not GRID match data.",
        "gameCount": len(games),
        "seriesCount": len(SERIES),
        "teams": sorted(TEAMS.values()),
        "champions": CHAMPIONS,
        "games": games,
    }


def main() -> None:
    pack = build()
    out = ROOT / "web" / "data" / "sample-drafts.json"
    out.write_text(json.dumps(pack, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({pack['gameCount']} games)")


if __name__ == "__main__":
    main()
