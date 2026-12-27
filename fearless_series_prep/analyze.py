"""Draft tendency counts. Every rate carries the sample it came from."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def _team_side(game: dict[str, Any], team: str) -> str | None:
    for entry in game.get("teams") or []:
        if entry.get("name") == team:
            return entry.get("side")
    return None


def filter_games(
    games: list[dict[str, Any]],
    *,
    team: str | None = None,
    side: str | None = None,
    game_number: str | None = None,
    patch: str | None = None,
) -> list[dict[str, Any]]:
    selected = []
    for game in games:
        team_side = _team_side(game, team) if team else None
        if team and team_side is None:
            continue
        if side and team and team_side != side:
            continue
        number = int(game.get("gameNumber") or 0)
        if game_number == "1" and number != 1:
            continue
        if game_number == "2" and number != 2:
            continue
        if game_number == "3+" and number < 3:
            continue
        if patch and game.get("patch") != patch:
            continue
        selected.append(game)
    return selected


def tendency_report(games: list[dict[str, Any]], team: str) -> dict[str, Any]:
    picks: Counter[str] = Counter()
    bans_by: Counter[str] = Counter()
    bans_against: Counter[str] = Counter()
    wins_when_picked: Counter[str] = Counter()
    first_picks: Counter[str] = Counter()
    played = 0
    wins = 0
    first_tower = 0
    first_tower_known = 0
    first_drake = 0
    first_drake_known = 0

    for game in games:
        side = _team_side(game, team)
        if side is None:
            continue
        played += 1
        won = game.get("winnerSide") == side
        if won:
            wins += 1
        opponent_side = "red" if side == "blue" else "blue"
        team_id = next(entry["id"] for entry in game["teams"] if entry.get("name") == team)
        for action in game.get("draft") or []:
            champion = action["champion"]
            if action["kind"] == "pick" and action.get("side") == side:
                picks[champion] += 1
                if won:
                    wins_when_picked[champion] += 1
                if int(action["sequence"]) == 7:
                    first_picks[champion] += 1
            elif action["kind"] == "ban" and action.get("side") == side:
                bans_by[champion] += 1
            elif action["kind"] == "ban" and action.get("side") == opponent_side:
                bans_against[champion] += 1
        tower = game.get("firstTower") or {}
        if tower.get("teamId") or tower.get("side"):
            first_tower_known += 1
            if tower.get("teamId") == team_id or (not tower.get("teamId") and tower.get("side") == side):
                first_tower += 1
        drake = game.get("firstDrake") or {}
        if drake.get("teamId") or drake.get("side"):
            first_drake_known += 1
            if drake.get("teamId") == team_id or (not drake.get("teamId") and drake.get("side") == side):
                first_drake += 1

    def rows(counter: Counter[str], extra: Counter[str] | None = None) -> list[dict[str, Any]]:
        out = []
        for champion, count in counter.most_common():
            item = {
                "champion": champion,
                "count": count,
                "games": played,
                "rate": round(count / played, 4) if played else 0,
            }
            if extra is not None:
                item["wins"] = extra[champion]
                item["winRate"] = round(extra[champion] / count, 4) if count else 0
            out.append(item)
        return out

    return {
        "team": team,
        "games": played,
        "wins": wins,
        "winRate": round(wins / played, 4) if played else 0,
        "picks": rows(picks, wins_when_picked),
        "bansByTeam": rows(bans_by),
        "bansAgainstTeam": rows(bans_against),
        "firstPicks": rows(first_picks),
        "firstTower": {"count": first_tower, "games": first_tower_known},
        "firstDrake": {"count": first_drake, "games": first_drake_known},
    }


def fearless_shift(games: list[dict[str, Any]], team: str) -> list[dict[str, Any]]:
    early = tendency_report(filter_games(games, team=team, game_number="1"), team)
    later = tendency_report(filter_games(games, team=team, game_number="3+"), team)
    early_picks = {row["champion"]: row for row in early["picks"]}
    later_picks = {row["champion"]: row for row in later["picks"]}
    names = set(early_picks) | set(later_picks)
    rows = []
    for name in names:
        early_row = early_picks.get(name, {"count": 0, "games": early["games"], "rate": 0})
        later_row = later_picks.get(name, {"count": 0, "games": later["games"], "rate": 0})
        rows.append(
            {
                "champion": name,
                "game1Count": early_row["count"],
                "game1Games": early["games"],
                "laterCount": later_row["count"],
                "laterGames": later["games"],
                "game1Rate": early_row["rate"],
                "laterRate": later_row["rate"],
            }
        )
    rows.sort(key=lambda row: (-row["game1Count"], -row["laterCount"], row["champion"]))
    return rows
