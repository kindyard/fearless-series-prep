/* Draft order, Fearless lockouts, and tendency counts.
   Shared by the page and the Node tests. */

export const DRAFT_ORDER = [
  [1, "ban", "blue"],
  [2, "ban", "red"],
  [3, "ban", "blue"],
  [4, "ban", "red"],
  [5, "ban", "blue"],
  [6, "ban", "red"],
  [7, "pick", "blue"],
  [8, "pick", "red"],
  [9, "pick", "red"],
  [10, "pick", "blue"],
  [11, "pick", "blue"],
  [12, "pick", "red"],
  [13, "ban", "red"],
  [14, "ban", "blue"],
  [15, "ban", "red"],
  [16, "ban", "blue"],
  [17, "pick", "red"],
  [18, "pick", "blue"],
  [19, "pick", "blue"],
  [20, "pick", "red"],
];

export function teamSide(game, team) {
  const found = (game.teams || []).find((entry) => entry.name === team);
  return found ? found.side : null;
}

export function teamId(game, team) {
  const found = (game.teams || []).find((entry) => entry.name === team);
  return found ? found.id : null;
}

export function filterGames(games, filters = {}) {
  const { team, side, gameNumber, patch } = filters;
  return games.filter((game) => {
    const sideOfTeam = team ? teamSide(game, team) : null;
    if (team && !sideOfTeam) return false;
    if (side && team && sideOfTeam !== side) return false;
    const number = Number(game.gameNumber || 0);
    if (gameNumber === "1" && number !== 1) return false;
    if (gameNumber === "2" && number !== 2) return false;
    if (gameNumber === "3+" && number < 3) return false;
    if (patch && game.patch !== patch) return false;
    return true;
  });
}

function ranked(counter, played, wins) {
  return [...counter.entries()]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .map(([champion, count]) => {
      const row = {
        champion,
        count,
        games: played,
        rate: played ? count / played : 0,
      };
      if (wins) {
        row.wins = wins.get(champion) || 0;
        row.winRate = count ? row.wins / count : 0;
      }
      return row;
    });
}

function bump(map, key) {
  map.set(key, (map.get(key) || 0) + 1);
}

export function tendencyReport(games, team) {
  const picks = new Map();
  const bansBy = new Map();
  const bansAgainst = new Map();
  const winsWhenPicked = new Map();
  const firstPicks = new Map();
  let played = 0;
  let wins = 0;
  let firstTower = 0;
  let firstTowerKnown = 0;
  let firstDrake = 0;
  let firstDrakeKnown = 0;

  for (const game of games) {
    const side = teamSide(game, team);
    if (!side) continue;
    played += 1;
    const won = game.winnerSide === side;
    if (won) wins += 1;
    const opponent = side === "blue" ? "red" : "blue";
    const id = teamId(game, team);
    for (const action of game.draft || []) {
      if (action.kind === "pick" && action.side === side) {
        bump(picks, action.champion);
        if (won) bump(winsWhenPicked, action.champion);
        if (Number(action.sequence) === 7) bump(firstPicks, action.champion);
      } else if (action.kind === "ban" && action.side === side) {
        bump(bansBy, action.champion);
      } else if (action.kind === "ban" && action.side === opponent) {
        bump(bansAgainst, action.champion);
      }
    }
    const tower = game.firstTower;
    if (tower && (tower.teamId || tower.side)) {
      firstTowerKnown += 1;
      if (tower.teamId === id || (!tower.teamId && tower.side === side)) firstTower += 1;
    }
    const drake = game.firstDrake;
    if (drake && (drake.teamId || drake.side)) {
      firstDrakeKnown += 1;
      if (drake.teamId === id || (!drake.teamId && drake.side === side)) firstDrake += 1;
    }
  }

  return {
    team,
    games: played,
    wins,
    winRate: played ? wins / played : 0,
    picks: ranked(picks, played, winsWhenPicked),
    bansByTeam: ranked(bansBy, played),
    bansAgainstTeam: ranked(bansAgainst, played),
    firstPicks: ranked(firstPicks, played),
    firstTower: { count: firstTower, games: firstTowerKnown },
    firstDrake: { count: firstDrake, games: firstDrakeKnown },
  };
}

export function fearlessShift(games, team) {
  const early = tendencyReport(filterGames(games, { team, gameNumber: "1" }), team);
  const later = tendencyReport(filterGames(games, { team, gameNumber: "3+" }), team);
  const names = new Set([
    ...early.picks.map((row) => row.champion),
    ...later.picks.map((row) => row.champion),
  ]);
  const earlyMap = new Map(early.picks.map((row) => [row.champion, row]));
  const laterMap = new Map(later.picks.map((row) => [row.champion, row]));
  return [...names]
    .map((champion) => {
      const a = earlyMap.get(champion) || { count: 0, rate: 0 };
      const b = laterMap.get(champion) || { count: 0, rate: 0 };
      return {
        champion,
        game1Count: a.count,
        game1Games: early.games,
        laterCount: b.count,
        laterGames: later.games,
        game1Rate: a.rate,
        laterRate: b.rate,
      };
    })
    .sort((a, b) => b.game1Count - a.game1Count || b.laterCount - a.laterCount || a.champion.localeCompare(b.champion));
}

export function fearlessLocked(previousGames) {
  const locked = new Set();
  for (const game of previousGames) {
    for (const action of game.actions || []) {
      if (action.kind === "pick") locked.add(action.champion);
    }
  }
  return locked;
}

export function orderFor(firstSide = "blue") {
  if (firstSide !== "red") return DRAFT_ORDER.map((row) => [...row]);
  return DRAFT_ORDER.map(([sequence, kind, side]) => [
    sequence,
    kind,
    side === "blue" ? "red" : "blue",
  ]);
}

export function nextSlot(actions, firstSide = "blue") {
  if (actions.length >= DRAFT_ORDER.length) return null;
  const [sequence, kind, side] = orderFor(firstSide)[actions.length];
  return { sequence, kind, side };
}

export function applyChampion(seriesGames, gameIndex, champion, firstSide = "blue") {
  const current = seriesGames[gameIndex];
  const slot = nextSlot(current.actions, firstSide);
  if (!slot) return { ok: false, reason: "This game's draft is already complete." };
  const previous = seriesGames.slice(0, gameIndex).filter((game) => game.actions.length === 20);
  const locked = fearlessLocked(previous);
  if (locked.has(champion)) {
    return {
      ok: false,
      reason: champion + " was picked earlier in this series, so Fearless rules lock it for game " + (gameIndex + 1) + ".",
    };
  }
  if (current.actions.some((action) => action.champion === champion)) {
    return { ok: false, reason: champion + " is already picked or banned in this game." };
  }
  current.actions.push({ ...slot, champion });
  return { ok: true, slot };
}

export function undoChampion(seriesGames, gameIndex) {
  const current = seriesGames[gameIndex];
  if (!current.actions.length) return false;
  current.actions.pop();
  return true;
}

export function pct(part, whole) {
  if (!whole) return "—";
  return Math.round((part / whole) * 100) + "%";
}

export function evidenceLine(team, row, verb) {
  if (!row || !row.games) return team + " has no games in this filter.";
  return team + " " + verb + " " + row.champion + " in " + row.count + " of " + row.games + " games (" + pct(row.count, row.games) + ").";
}
