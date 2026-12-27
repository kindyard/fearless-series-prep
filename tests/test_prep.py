import json
import tempfile
import unittest
from pathlib import Path

from fearless_series_prep.analyze import fearless_shift, filter_games, tendency_report
from fearless_series_prep.draft import (
    DRAFT_ORDER,
    DraftAction,
    DraftError,
    GameDraft,
    fearless_locked,
    remaining_pool,
    validate_series,
)
from fearless_series_prep.grid_loader import extract_series

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "web" / "data" / "sample-drafts.json"


def actions_from(game):
    return [
        DraftAction(item["sequence"], item["kind"], item["side"], item["champion"])
        for item in game["draft"]
    ]


class DraftRulesTest(unittest.TestCase):
    def test_order_has_twenty_slots(self):
        self.assertEqual(len(DRAFT_ORDER), 20)
        self.assertEqual(DRAFT_ORDER[0], (1, "ban", "blue"))
        self.assertEqual(DRAFT_ORDER[6], (7, "pick", "blue"))
        self.assertEqual(DRAFT_ORDER[-1], (20, "pick", "red"))

    def test_sample_series_obey_fearless(self):
        pack = json.loads(SAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(pack["source"], "sample-fixture")
        self.assertIn("invented", pack["label"].lower())
        grouped = {}
        for game in pack["games"]:
            grouped.setdefault(game["seriesId"], []).append(game)
        for series_id, games in grouped.items():
            games.sort(key=lambda game: game["gameNumber"])
            drafts = [
                GameDraft(game["gameNumber"], actions_from(game))
                for game in games
            ]
            validate_series(drafts)

    def test_repeat_pick_is_rejected(self):
        pack = json.loads(SAMPLE.read_text(encoding="utf-8"))
        game1 = next(game for game in pack["games"] if game["gameId"] == "sample-s1-g1")
        game2 = next(game for game in pack["games"] if game["gameId"] == "sample-s1-g2")
        first = GameDraft(1, actions_from(game1))
        second_actions = actions_from(game2)
        picked = first.picks()[0]
        second_actions[6] = DraftAction(
            second_actions[6].sequence,
            second_actions[6].kind,
            second_actions[6].side,
            picked,
        )
        with self.assertRaises(DraftError):
            validate_series([first, GameDraft(2, second_actions)])

    def test_locked_pool_excludes_earlier_picks(self):
        previous = [GameDraft(1, [DraftAction(7, "pick", "blue", "Ahri")])]
        self.assertEqual(fearless_locked(previous), {"Ahri"})
        current = GameDraft(2, [DraftAction(1, "ban", "blue", "Ashe")])
        left = remaining_pool(["Ahri", "Ashe", "Jinx"], previous, current)
        self.assertEqual(left, ["Jinx"])


class TendencyTest(unittest.TestCase):
    def setUp(self):
        self.pack = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_rates_keep_their_sample_size(self):
        report = tendency_report(self.pack["games"], "Harbor Lanterns")
        self.assertGreater(report["games"], 0)
        top = report["picks"][0]
        self.assertEqual(top["games"], report["games"])
        self.assertLessEqual(top["count"], report["games"])
        self.assertEqual(report["wins"] <= report["games"], True)

    def test_game_number_filter(self):
        later = filter_games(self.pack["games"], team="Harbor Lanterns", game_number="3+")
        self.assertTrue(later)
        self.assertTrue(all(game["gameNumber"] >= 3 for game in later))

    def test_shift_compares_game_one_and_later(self):
        rows = fearless_shift(self.pack["games"], "Harbor Lanterns")
        self.assertTrue(rows)
        self.assertIn("game1Games", rows[0])
        self.assertIn("laterGames", rows[0])


class LoaderTest(unittest.TestCase):
    def test_extracts_draft_from_plain_jsonl(self):
        lines = []
        champions = [f"Champ{i}" for i in range(1, 21)]
        for sequence, kind, side in DRAFT_ORDER:
            event_type = "team-banned-character" if kind == "ban" else "team-picked-character"
            lines.append(
                {
                    "sequenceNumber": sequence,
                    "events": [
                        {
                            "type": event_type,
                            "actor": {
                                "id": "blue-team" if side == "blue" else "red-team",
                                "state": {"name": side, "side": side},
                            },
                            "target": {"state": {"name": champions[sequence - 1]}},
                            "seriesStateDelta": {
                                "games": [
                                    {
                                        "id": "game-1",
                                        "draftActions": [{"sequenceNumber": sequence}],
                                    }
                                ]
                            },
                        }
                    ],
                }
            )
        lines.append(
            {
                "sequenceNumber": 21,
                "events": [
                    {
                        "type": "player-destroyed-tower",
                        "actor": {"id": "p1", "state": {"teamId": "blue-team", "side": "blue"}},
                        "seriesState": {
                            "games": [{"id": "game-1", "clock": {"currentSeconds": 900}}]
                        },
                    }
                ],
            }
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events_1_grid.jsonl"
            path.write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")
            extracted = extract_series(path)
        draft = extracted["drafts"]["game-1"]
        self.assertEqual(len(draft), 20)
        self.assertEqual(draft[1]["champion"], "Champ1")
        self.assertEqual(draft[7]["kind"], "pick")
        self.assertEqual(extracted["first_tower"]["game-1"]["teamId"], "blue-team")
        self.assertEqual(extracted["first_tower"]["game-1"]["seconds"], 900)


if __name__ == "__main__":
    unittest.main()
