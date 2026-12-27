import {
  DRAFT_ORDER,
  applyChampion,
  evidenceLine,
  fearlessLocked,
  fearlessShift,
  filterGames,
  nextSlot,
  orderFor,
  pct,
  tendencyReport,
  undoChampion,
} from "./engine.js";

const state = {
  pack: null,
  team: "",
  side: "",
  gameNumber: "",
  patch: "",
  boardTeamBlue: "",
  boardTeamRed: "",
  gameIndex: 0,
  firstSide: "blue",
  series: Array.from({ length: 5 }, (_, index) => ({ gameNumber: index + 1, actions: [] })),
  message: "",
};

const $ = (id) => document.getElementById(id);

function optionList(select, values, selected) {
  select.innerHTML = "";
  for (const value of values) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    if (value === selected) option.selected = true;
    select.appendChild(option);
  }
}

function setBanner() {
  const banner = $("data-banner");
  banner.textContent = state.pack.label;
  banner.dataset.source = state.pack.source;
}

function currentGames() {
  return filterGames(state.pack.games, {
    team: state.team,
    side: state.side,
    gameNumber: state.gameNumber,
    patch: state.patch,
  });
}

function renderTable(target, rows, columns) {
  const body = $(target);
  body.innerHTML = "";
  if (!rows.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = columns;
    td.textContent = "No games match these filters.";
    tr.appendChild(td);
    body.appendChild(tr);
    return;
  }
  for (const row of rows.slice(0, 8)) {
    const tr = document.createElement("tr");
    const cells = [
      row.champion,
      row.count + " / " + row.games,
      pct(row.count, row.games),
    ];
    if (columns === 4) {
      cells.push(row.wins + " / " + row.count + " (" + pct(row.wins, row.count) + ")");
    }
    for (const text of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.appendChild(td);
    }
    body.appendChild(tr);
  }
}

function renderScout() {
  const games = currentGames();
  const report = tendencyReport(games, state.team);
  $("sample-size").textContent =
    report.games + " games in view · " + report.wins + " wins (" + pct(report.wins, report.games) + ")";

  const insights = [];
  if (report.picks[0]) insights.push(evidenceLine(state.team, report.picks[0], "picked"));
  if (report.bansByTeam[0]) insights.push(evidenceLine(state.team, report.bansByTeam[0], "banned"));
  if (report.bansAgainstTeam[0]) {
    insights.push(evidenceLine(state.team, report.bansAgainstTeam[0], "saw the other side ban"));
  }
  if (report.firstPicks[0] && report.firstPicks[0].count) {
    insights.push(
      state.team + " made the opening pick of the draft on " + report.firstPicks[0].champion +
      " in " + report.firstPicks[0].count + " of " + report.games + " games in this view."
    );
  }
  if (report.firstTower.games) {
    insights.push(
      "First tower: " + report.firstTower.count + " of " + report.firstTower.games +
      " games with a recorded first tower (" + pct(report.firstTower.count, report.firstTower.games) + ")."
    );
  }
  if (report.firstDrake.games) {
    insights.push(
      "First dragon: " + report.firstDrake.count + " of " + report.firstDrake.games +
      " games with a recorded first dragon (" + pct(report.firstDrake.count, report.firstDrake.games) + ")."
    );
  }
  if (report.games > 0 && report.games < 5) {
    insights.push("This filter has fewer than 5 games, so treat the rates as a hint, not a habit.");
  }
  const list = $("insights");
  list.innerHTML = "";
  for (const line of insights) {
    const li = document.createElement("li");
    li.textContent = line;
    list.appendChild(li);
  }
  if (!insights.length) {
    const li = document.createElement("li");
    li.textContent = "Choose a team to see pick and ban counts.";
    list.appendChild(li);
  }

  renderTable("picks-body", report.picks, 4);
  renderTable("bans-body", report.bansByTeam, 3);
  renderTable("against-body", report.bansAgainstTeam, 3);

  const shift = fearlessShift(
    filterGames(state.pack.games, { team: state.team, side: state.side, patch: state.patch }),
    state.team
  );
  const shiftBody = $("shift-body");
  shiftBody.innerHTML = "";
  for (const row of shift.slice(0, 8)) {
    const tr = document.createElement("tr");
    const values = [
      row.champion,
      row.game1Count + " / " + row.game1Games,
      row.laterCount + " / " + row.laterGames,
    ];
    for (const text of values) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.appendChild(td);
    }
    shiftBody.appendChild(tr);
  }
  if (!shift.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 3;
    td.textContent = "No pick history for this team in the current side or patch filter.";
    tr.appendChild(td);
    shiftBody.appendChild(tr);
  }
  renderBoard();
}

function championPool() {
  const names = new Set(state.pack.champions || []);
  for (const game of state.pack.games) {
    for (const action of game.draft || []) names.add(action.champion);
  }
  return [...names].sort((a, b) => a.localeCompare(b));
}

function renderBoard() {
  const tabs = $("game-tabs");
  tabs.innerHTML = "";
  state.series.forEach((game, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "tab" + (index === state.gameIndex ? " is-active" : "");
    button.textContent = "Game " + game.gameNumber;
    button.setAttribute("aria-pressed", index === state.gameIndex ? "true" : "false");
    button.addEventListener("click", () => {
      state.gameIndex = index;
      state.message = "";
      renderBoard();
    });
    tabs.appendChild(button);
  });

  const current = state.series[state.gameIndex];
  const slot = nextSlot(current.actions, state.firstSide);
  const turn = $("turn-line");
  if (!slot) {
    turn.textContent = "Game " + current.gameNumber + " draft is complete.";
  } else {
    const acting = slot.side === "blue" ? state.boardTeamBlue : state.boardTeamRed;
    turn.textContent =
      "Next: " + slot.kind + " " + slot.sequence + " of 20 · " + slot.side + " side" +
      (acting ? " · " + acting : "");
  }

  const previous = state.series.slice(0, state.gameIndex).filter((game) => game.actions.length === 20);
  const locked = fearlessLocked(previous);
  $("locked-line").textContent = locked.size
    ? locked.size + " champions locked from earlier games: " + [...locked].sort().join(", ")
    : "No Fearless lockouts yet. Lockouts start after a completed earlier game.";

  const slots = $("draft-slots");
  slots.innerHTML = "";
  orderFor(state.firstSide).forEach(([sequence, kind, side], index) => {
    const action = current.actions[index];
    const item = document.createElement("li");
    item.className = "slot " + side + (action ? " filled" : "") + (index === current.actions.length ? " next" : "");
    const label = document.createElement("span");
    label.className = "slot-meta";
    label.textContent = sequence + " · " + kind + " · " + side;
    const name = document.createElement("strong");
    name.textContent = action ? action.champion : "Open";
    item.append(label, name);
    slots.appendChild(item);
  });

  const pool = $("champion-pool");
  pool.innerHTML = "";
  const usedHere = new Set(current.actions.map((action) => action.champion));
  for (const champion of championPool()) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "champ";
    button.textContent = champion;
    const isLocked = locked.has(champion);
    const isUsed = usedHere.has(champion);
    if (isLocked) button.classList.add("locked");
    if (isUsed) button.classList.add("used");
    button.disabled = Boolean(!slot) || isLocked || isUsed;
    button.title = isLocked
      ? champion + " is locked by an earlier pick in this series"
      : isUsed
        ? champion + " is already used in this game"
        : "Place " + champion;
    button.addEventListener("click", () => {
      const result = applyChampion(state.series, state.gameIndex, champion, state.firstSide);
      state.message = result.ok ? "" : result.reason;
      renderBoard();
    });
    pool.appendChild(button);
  }

  $("board-message").textContent = state.message;
  renderSuggestions(locked, usedHere);
}

function renderSuggestions(locked, usedHere) {
  const opponent = state.team;
  const report = tendencyReport(
    filterGames(state.pack.games, { team: opponent, patch: state.patch }),
    opponent
  );
  const box = $("suggestions");
  box.innerHTML = "";
  const available = report.picks.filter((row) => !locked.has(row.champion) && !usedHere.has(row.champion));
  if (!available.length) {
    const p = document.createElement("p");
    p.textContent = "No remaining priority picks for " + opponent + " under the current locks.";
    box.appendChild(p);
    return;
  }
  const intro = document.createElement("p");
  intro.textContent =
    "Still available, and picked often by " + opponent + " in the loaded games:";
  box.appendChild(intro);
  const list = document.createElement("ul");
  for (const row of available.slice(0, 5)) {
    const li = document.createElement("li");
    li.textContent = evidenceLine(opponent, row, "picked");
    list.appendChild(li);
  }
  box.appendChild(list);
}

function downloadPlan() {
  const payload = {
    blue: state.boardTeamBlue,
    red: state.boardTeamRed,
    games: state.series.map((game) => ({
      gameNumber: game.gameNumber,
      actions: game.actions,
    })),
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "series-plan.json";
  link.click();
  URL.revokeObjectURL(url);
}

function bindPack(pack) {
  if (!pack || !Array.isArray(pack.games) || !pack.games.length) {
    throw new Error("That file does not contain any draft games.");
  }
  state.pack = pack;
  const teams = [...new Set(pack.teams || pack.games.flatMap((game) => game.teams.map((team) => team.name)))].sort();
  const preferred = teams.includes("Cloud9 Kia")
    ? "Cloud9 Kia"
    : teams.includes("Harbor Lanterns")
      ? "Harbor Lanterns"
      : teams[0];
  state.team = preferred;
  state.boardTeamBlue = preferred;
  state.boardTeamRed = teams.find((name) => name !== preferred) || preferred;
  state.patch = "";
  state.side = "";
  state.gameNumber = "";
  optionList($("team-select"), teams, state.team);
  optionList($("blue-select"), teams, state.boardTeamBlue);
  optionList($("red-select"), teams, state.boardTeamRed);
  const patches = ["", ...new Set(pack.games.map((game) => game.patch).filter(Boolean))];
  const patchSelect = $("patch-select");
  patchSelect.innerHTML = "";
  for (const patch of patches) {
    const option = document.createElement("option");
    option.value = patch;
    option.textContent = patch || "All patches";
    patchSelect.appendChild(option);
  }
  $("side-select").value = "";
  $("game-select").value = "";
  setBanner();
  $("coverage").textContent =
    pack.gameCount + " games · " + pack.seriesCount + " series · " + teams.length + " teams";
  renderScout();
}

async function loadSample() {
  const response = await fetch("data/sample-drafts.json");
  if (!response.ok) throw new Error("Could not load the sample fixture.");
  bindPack(await response.json());
}

function wire() {
  $("team-select").addEventListener("change", (event) => {
    state.team = event.target.value;
    renderScout();
  });
  $("side-select").addEventListener("change", (event) => {
    state.side = event.target.value;
    renderScout();
  });
  $("game-select").addEventListener("change", (event) => {
    state.gameNumber = event.target.value;
    renderScout();
  });
  $("patch-select").addEventListener("change", (event) => {
    state.patch = event.target.value;
    renderScout();
  });
  $("blue-select").addEventListener("change", (event) => {
    state.boardTeamBlue = event.target.value;
    renderBoard();
  });
  $("red-select").addEventListener("change", (event) => {
    state.boardTeamRed = event.target.value;
    renderBoard();
  });
  $("undo-btn").addEventListener("click", () => {
    undoChampion(state.series, state.gameIndex);
    state.message = "";
    renderBoard();
  });
  $("reset-game-btn").addEventListener("click", () => {
    state.series[state.gameIndex].actions = [];
    state.message = "";
    renderBoard();
  });
  $("reset-series-btn").addEventListener("click", () => {
    state.series = Array.from({ length: 5 }, (_, index) => ({ gameNumber: index + 1, actions: [] }));
    state.gameIndex = 0;
    state.message = "";
    renderBoard();
  });
  $("first-side-select").addEventListener("change", (event) => {
    state.firstSide = event.target.value;
    state.series = Array.from({ length: 5 }, (_, index) => ({ gameNumber: index + 1, actions: [] }));
    state.gameIndex = 0;
    state.message = "Draft order reset because the first action side changed.";
    renderBoard();
  });
  $("save-btn").addEventListener("click", downloadPlan);
  $("sample-btn").addEventListener("click", () => {
    loadSample().catch((error) => {
      $("data-banner").textContent = error.message;
    });
  });
  $("pack-input").addEventListener("change", async (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    try {
      const pack = JSON.parse(await file.text());
      bindPack(pack);
    } catch (error) {
      $("data-banner").textContent = "Could not read that scout pack. " + error.message;
    }
  });
}

wire();
loadSample().catch((error) => {
  $("data-banner").textContent = error.message;
});
