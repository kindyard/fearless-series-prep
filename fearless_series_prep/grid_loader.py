"""Build a local scout pack from a clone of the official GRID starter data.

The pack is written outside git. It contains draft actions and a few early-game
markers derived from the feeds, so it stays on the machine that built it.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Any

from .open_feed import iter_envelopes

DRAKE_TYPES = {
    "player-completed-slayMountainDrake",
    "player-completed-slayInfernalDrake",
    "player-completed-slayOceanDrake",
    "player-completed-slayCloudDrake",
    "player-completed-slayHextechDrake",
    "player-completed-slayChemtechDrake",
    "player-completed-slayElderDragon",
}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _game_id_from_event(event: dict[str, Any]) -> str | None:
    for key in ("seriesStateDelta", "seriesState"):
        games = (event.get(key) or {}).get("games") or []
        if games and games[0].get("id"):
            return str(games[0]["id"])
    return None


def _clock_seconds(event: dict[str, Any]) -> int | None:
    for key in ("seriesState", "seriesStateDelta"):
        games = (event.get(key) or {}).get("games") or []
        if not games:
            continue
        clock = games[0].get("clock") or {}
        if "currentSeconds" in clock:
            return int(clock["currentSeconds"])
    return None


def load_lol_index(data_dir: Path) -> dict[str, Any]:
    games_path = data_dir / "meta" / "games.csv"
    series_path = data_dir / "lol" / "series.csv"
    if not games_path.is_file() or not series_path.is_file():
        raise FileNotFoundError(
            f"{data_dir} does not look like the GRID starter repo (missing meta/games.csv or lol/series.csv)"
        )
    games = [row for row in _read_csv(games_path) if row.get("title") == "lol"]
    series = _read_csv(series_path)
    by_game: dict[str, dict[str, str]] = {}
    for row in games:
        # Prefer the first session when a series was recorded twice.
        existing = by_game.get(row["game_id"])
        if existing is None or int(row.get("session") or 1) < int(existing.get("session") or 1):
            by_game[row["game_id"]] = row
    series_meta = {row["series_id"]: row for row in series}
    champions = [
        row["name"]
        for row in _read_csv(data_dir / "meta" / "characters.csv")
        if row.get("title") == "lol" and row.get("name")
    ]
    return {
        "games": by_game,
        "series": series_meta,
        "champions": sorted(set(champions)),
    }


def extract_series(path: Path) -> dict[str, Any]:
    drafts: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)
    first_tower: dict[str, dict[str, Any]] = {}
    first_drake: dict[str, dict[str, Any]] = {}
    started: dict[str, int] = {}
    session = 0
    for envelope in iter_envelopes(path):
        for event in envelope.get("events") or []:
            kind = event.get("type")
            if kind == "grid-started-feed":
                session += 1
            game_id = _game_id_from_event(event)
            if kind == "series-started-game" and game_id:
                started[game_id] = int(
                    ((event.get("seriesState") or {}).get("games") or [{}])[0].get("sequenceNumber") or 0
                )
            if kind in ("team-banned-character", "team-picked-character") and game_id:
                actor = event.get("actor") or {}
                state = actor.get("state") or {}
                target = (event.get("target") or {}).get("state") or {}
                delta_games = (event.get("seriesStateDelta") or {}).get("games") or []
                actions = (delta_games[0].get("draftActions") if delta_games else None) or []
                sequence = actions[0].get("sequenceNumber") if actions else None
                champion = target.get("name") or (
                    (actions[0].get("draftable") or {}).get("name") if actions else None
                )
                if sequence is None or not champion:
                    continue
                if int(sequence) in drafts[game_id]:
                    continue
                drafts[game_id][int(sequence)] = {
                    "sequence": int(sequence),
                    "kind": "ban" if kind == "team-banned-character" else "pick",
                    "side": state.get("side"),
                    "teamId": str(actor.get("id") or ""),
                    "team": state.get("name") or "",
                    "champion": champion,
                    "session": session,
                }
            if kind in ("player-destroyed-tower", "team-destroyed-tower") and game_id:
                if game_id not in first_tower:
                    actor = event.get("actor") or {}
                    state = actor.get("state") or {}
                    team_id = str(state.get("teamId") or actor.get("id") or "")
                    first_tower[game_id] = {
                        "teamId": team_id,
                        "side": state.get("side"),
                        "seconds": _clock_seconds(event),
                    }
            if kind in DRAKE_TYPES and game_id and game_id not in first_drake:
                actor = event.get("actor") or {}
                state = actor.get("state") or {}
                first_drake[game_id] = {
                    "teamId": str(state.get("teamId") or ""),
                    "side": state.get("side"),
                    "seconds": _clock_seconds(event),
                    "drake": kind.removeprefix("player-completed-slay"),
                }
    return {
        "drafts": drafts,
        "first_tower": first_tower,
        "first_drake": first_drake,
        "started": started,
    }


def build_pack(data_dir: Path) -> dict[str, Any]:
    index = load_lol_index(data_dir)
    lol_dir = data_dir / "lol"
    packed_games: list[dict[str, Any]] = []
    skipped = {"invalid_session": 0, "unfinished": 0, "missing_draft": 0, "missing_file": 0}
    files = sorted(lol_dir.glob("events_*_grid.jsonl.zst")) + sorted(lol_dir.glob("events_*_grid.jsonl"))
    if not files:
        raise FileNotFoundError(f"no League of Legends feeds found in {lol_dir}")

    for path in files:
        series_id = path.name.split("_")[1]
        extracted = extract_series(path)
        for game_id, actions_by_seq in extracted["drafts"].items():
            meta = index["games"].get(game_id)
            if meta is None:
                skipped["missing_draft"] += 1
                continue
            if str(meta.get("session_valid")) != "True":
                skipped["invalid_session"] += 1
                continue
            if str(meta.get("finished")) != "True":
                skipped["unfinished"] += 1
                continue
            actions = [actions_by_seq[key] for key in sorted(actions_by_seq)]
            if len(actions) < 20:
                skipped["missing_draft"] += 1
                continue
            teams = []
            for slot in ("1", "2"):
                teams.append(
                    {
                        "id": meta[f"team{slot}_id"],
                        "name": meta[f"team{slot}_name"],
                        "side": meta[f"team{slot}_side"],
                    }
                )
            winner_id = meta.get("winner_team_id") or ""
            winner_side = next((team["side"] for team in teams if team["id"] == winner_id), "")
            series_row = index["series"].get(meta["series_id"]) or index["series"].get(series_id) or {}
            tower = extracted["first_tower"].get(game_id)
            drake = extracted["first_drake"].get(game_id)
            packed_games.append(
                {
                    "seriesId": meta["series_id"],
                    "gameId": game_id,
                    "gameNumber": int(meta["game_number"]),
                    "patch": meta.get("patch") or "",
                    "event": series_row.get("event") or "",
                    "teams": teams,
                    "winnerSide": winner_side,
                    "winnerTeamId": winner_id,
                    "draft": [
                        {
                            "sequence": action["sequence"],
                            "kind": action["kind"],
                            "side": action["side"],
                            "teamId": action["teamId"],
                            "champion": action["champion"],
                        }
                        for action in actions
                    ],
                    "firstTower": tower,
                    "firstDrake": drake,
                }
            )

    packed_games.sort(key=lambda game: (game["seriesId"], game["gameNumber"], game["gameId"]))
    teams = sorted(
        {
            team["name"]
            for game in packed_games
            for team in game["teams"]
            if team.get("name")
        }
    )
    return {
        "schema": "fearless-series-prep-pack/v1",
        "source": "grid-local",
        "label": "Local GRID scout pack. Keep this file off public repos and websites.",
        "redistribution": "Do not commit or publish this file. It is derived from hackathon GRID data.",
        "gameCount": len(packed_games),
        "seriesCount": len({game["seriesId"] for game in packed_games}),
        "teams": teams,
        "champions": index["champions"],
        "skipped": skipped,
        "games": packed_games,
    }
