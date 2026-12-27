"""Standard professional draft order and Fearless Series lockouts.

Draft order used by professional League of Legends play, and observed in the
hackathon GRID feeds:

1-6   bans, blue then red, alternating
7-12  picks: blue, red, red, blue, blue, red
13-16 bans: red, blue, red, blue
17-20 picks: red, blue, blue, red

Fearless Series rule used here: a champion picked by either team in an earlier
game of the same series cannot be picked or banned later in that series.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DRAFT_ORDER: list[tuple[int, str, str]] = [
    (1, "ban", "blue"),
    (2, "ban", "red"),
    (3, "ban", "blue"),
    (4, "ban", "red"),
    (5, "ban", "blue"),
    (6, "ban", "red"),
    (7, "pick", "blue"),
    (8, "pick", "red"),
    (9, "pick", "red"),
    (10, "pick", "blue"),
    (11, "pick", "blue"),
    (12, "pick", "red"),
    (13, "ban", "red"),
    (14, "ban", "blue"),
    (15, "ban", "red"),
    (16, "ban", "blue"),
    (17, "pick", "red"),
    (18, "pick", "blue"),
    (19, "pick", "blue"),
    (20, "pick", "red"),
]


@dataclass
class DraftAction:
    sequence: int
    kind: str
    side: str
    champion: str


@dataclass
class GameDraft:
    game_number: int
    actions: list[DraftAction] = field(default_factory=list)

    def picks(self) -> list[str]:
        return [a.champion for a in self.actions if a.kind == "pick"]

    def bans(self) -> list[str]:
        return [a.champion for a in self.actions if a.kind == "ban"]


class DraftError(ValueError):
    """Raised when a draft action breaks the order or Fearless rules."""


def expected_slot(sequence: int) -> tuple[int, str, str]:
    if sequence < 1 or sequence > len(DRAFT_ORDER):
        raise DraftError(f"sequence {sequence} is outside the 20-action draft")
    return DRAFT_ORDER[sequence - 1]


def fearless_locked(previous_games: list[GameDraft]) -> set[str]:
    locked: set[str] = set()
    for game in previous_games:
        locked.update(game.picks())
    return locked


def validate_game(game: GameDraft, previous_games: list[GameDraft] | None = None) -> None:
    previous_games = previous_games or []
    locked = fearless_locked(previous_games)
    seen: set[str] = set()
    if len(game.actions) > len(DRAFT_ORDER):
        raise DraftError("a game draft cannot have more than 20 actions")
    for index, action in enumerate(game.actions, start=1):
        seq, kind, side = expected_slot(index)
        if action.sequence != seq or action.kind != kind or action.side != side:
            raise DraftError(
                f"action {index} should be {kind} by {side}, "
                f"got {action.kind} by {action.side} (sequence {action.sequence})"
            )
        name = action.champion.strip()
        if not name:
            raise DraftError(f"action {index} is missing a champion")
        if name in seen:
            raise DraftError(f"{name} is already used in game {game.game_number}")
        if name in locked:
            raise DraftError(
                f"{name} was picked earlier in this series and is locked for game {game.game_number}"
            )
        seen.add(name)


def validate_series(games: list[GameDraft]) -> None:
    if len(games) > 5:
        raise DraftError("a series has at most 5 games")
    previous: list[GameDraft] = []
    for expected_number, game in enumerate(games, start=1):
        if game.game_number != expected_number:
            raise DraftError(
                f"game numbers must be consecutive starting at 1, found {game.game_number}"
            )
        validate_game(game, previous)
        previous.append(game)


def remaining_pool(champions: list[str], previous_games: list[GameDraft], current: GameDraft) -> list[str]:
    blocked = fearless_locked(previous_games)
    blocked.update(a.champion for a in current.actions)
    return [name for name in champions if name not in blocked]
