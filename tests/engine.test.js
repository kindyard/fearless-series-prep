import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  applyChampion,
  fearlessLocked,
  fearlessShift,
  filterGames,
  nextSlot,
  orderFor,
  tendencyReport,
} from "../web/engine.js";

const pack = JSON.parse(readFileSync(new URL("../web/data/sample-drafts.json", import.meta.url)));

test("sample fixture is labeled as invented", () => {
  assert.equal(pack.source, "sample-fixture");
  assert.match(pack.label, /invented/i);
  assert.equal(pack.games.length, pack.gameCount);
});

test("tendency rows carry the games they came from", () => {
  const report = tendencyReport(pack.games, "Harbor Lanterns");
  assert.ok(report.games > 0);
  assert.equal(report.picks[0].games, report.games);
  assert.ok(report.picks[0].count <= report.games);
});

test("game 3+ filter drops earlier games", () => {
  const later = filterGames(pack.games, { team: "Ridge Wardens", gameNumber: "3+" });
  assert.ok(later.length > 0);
  assert.ok(later.every((game) => game.gameNumber >= 3));
});

test("fearless shift reports both sample sizes", () => {
  const rows = fearlessShift(pack.games, "Harbor Lanterns");
  assert.ok(rows.length > 0);
  assert.equal(typeof rows[0].game1Games, "number");
  assert.equal(typeof rows[0].laterGames, "number");
});

test("red-first order mirrors the opening ban", () => {
  assert.deepEqual(nextSlot([], "blue"), { sequence: 1, kind: "ban", side: "blue" });
  assert.deepEqual(nextSlot([], "red"), { sequence: 1, kind: "ban", side: "red" });
  assert.equal(orderFor("red")[6][2], "red");
});

test("fearless lock blocks a champion picked in a completed earlier game", () => {
  const series = Array.from({ length: 5 }, (_, index) => ({ gameNumber: index + 1, actions: [] }));
  const game1 = pack.games.find((game) => game.gameId === "sample-s1-g1");
  series[0].actions = game1.draft.map((action) => ({
    sequence: action.sequence,
    kind: action.kind,
    side: action.side,
    champion: action.champion,
  }));
  const locked = fearlessLocked(series.slice(0, 1));
  const picked = series[0].actions.find((action) => action.kind === "pick").champion;
  assert.ok(locked.has(picked));
  const blocked = applyChampion(series, 1, picked);
  assert.equal(blocked.ok, false);
  const open = pack.champions.find((name) => !locked.has(name));
  const placed = applyChampion(series, 1, open);
  assert.equal(placed.ok, true);
  assert.equal(series[1].actions[0].champion, open);
});

test("a champion cannot be used twice in the same game", () => {
  const series = [{ gameNumber: 1, actions: [] }];
  assert.equal(applyChampion(series, 0, "Ahri").ok, true);
  const again = applyChampion(series, 0, "Ahri");
  assert.equal(again.ok, false);
});
