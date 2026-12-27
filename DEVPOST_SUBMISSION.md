# Devpost submission draft

Status: staged, not submitted.
Category: Category 2 (LoL): Macro Scouting & Draft Management System
Deadline: January 12, 2027, 11:00 AM PT

## Project name

Fearless Series Prep

## Tagline

A League of Legends draft desk that keeps the sample size beside every tendency, then plans a Fearless series without losing the locked champions.

## Inspiration

Before a series, a coach wants straight answers: what does this opponent keep picking, what do they ban, and how does that change in game 3 or game 5 when Fearless rules have already removed earlier picks? Those answers often live in separate sheets. The draft itself is another sheet, and a champion used in game 1 is easy to leave on the board by mistake.

## What it does

Fearless Series Prep is a browser draft desk.

The scout panel filters one team by side, patch, and game number. It lists picked champions, bans by that team, and bans against them. Each row shows the count and the number of games, for example "4 / 9". Short notes repeat the same evidence in a sentence, and they warn when a filter has fewer than 5 games.

A second table compares game 1 picks with game 3 or later. First tower and first dragon counts sit with the draft notes, so early-game context is next to the picks rather than in another file.

The series board follows the professional order: six opening bans, six picks, four bans, four picks. Some 2026 matches start with a red-side ban, so the board can switch which side acts first. After a game is complete, champions picked by either team are locked for the later games. The coach can undo, clear one game, clear the series, and save the plan as a local file.

The public page opens on an invented sample. Official GRID data can be turned into a local scout pack and opened from the browser. That pack is not published with the site.

## How we built it

Python reads a local clone of the Cloud9 GRID starter, streams the League of Legends feeds, and writes a scout pack outside git. The page is static HTML, CSS, and JavaScript, so a judge can open it without installing a database.

PyCharm 2025.3 Community was used to inspect the project. The inspection run is the JetBrains step we can document honestly. JetBrains Air and Junie were not used.

## Challenges

The GRID license does not allow committing the data or a reconstructable extract. The public demo therefore uses a labeled sample fixture, and the GRID pack stays local.

Draft order is not always blue-first. In the local League of Legends feeds, 236 complete drafts began with a red ban, mostly in 2026 events. The board has a first-ban control for that.

Two feeds did not follow the usual 20-action pattern exactly. Those games can still be counted for picks and bans, but the board itself uses the standard order.

## Accomplishments

- A coach-facing view with sample sizes, not a chat prompt.
- Fearless lockouts across a planned series.
- A local GRID adapter that leaves the licensed data out of the repository.
- Automated tests for the draft rules, the sample fixture, and the feed reader.

## What we learned

A rate without its denominator is easy to over-read. Showing "4 of 9" keeps a small sample honest.

## What's next

Add player-level champion pools from the roster table, still loaded locally, and let a coach mark a planned ban before the draft clock starts.

## Built with

- Python
- JavaScript
- PyCharm 2025.3 Community
- Official GRID League of Legends data, optional and local only

## Methodology write-up

The tool answers two coaching questions from the Category 2 brief.

"What pick and ban tendencies repeat most often for this opponent?" The scout panel counts each champion the selected team picked or banned, and each champion the other side banned against them. Every row keeps its game count. Filters narrow the same counts to blue or red, to one patch, or to a game number.

"How does the opponent's draft strategy shift in a Fearless Draft Game 3, 4, or 5 scenario?" The comparison table puts game 1 pick counts next to game 3-and-later pick counts, each with its own denominator. The series board then applies the Fearless lock: a champion picked by either team in an earlier completed game cannot be picked or banned later in that series.

Recommendations stay tied to those counts. The board lists the opponent's most picked champions that are still available under the current locks. It does not invent a win probability.

## JetBrains tools used

PyCharm 2025.3 Community (build PY-253.28294.336) inspected the Python and front-end files. The `.idea` project files are in the repository. No Junie or JetBrains Air session was used, so this entry does not claim the optional AI workflow bonus.

## Links to fill in

- Code: https://github.com/kindyard/fearless-series-prep
- Demo: https://kindyard.github.io/fearless-series-prep/web/
- Video: not recorded. Rules ask for a public YouTube video under 3 minutes that shows the project working. Human narration is not stated as a requirement.

## Demo video script (about 2 minutes 20 seconds)

Target length: under 3 minutes. Show the project in the browser. Do not add copyrighted music.

0:00–0:20
"This is Fearless Series Prep, a League of Legends draft desk for series preparation. The page is on the invented sample fixture. These clubs and results are not GRID match data."

0:20–0:55
Show Harbor Lanterns. Read one insight with its count. Change Game in series to Game 3 or later, and point at the new sample size. Point at the game 1 versus game 3+ table.

0:55–1:25
Change the side filter, then set it back. Mention first tower and first dragon counts as supporting context.

1:25–2:05
On the series board, place the opening bans and picks for game 1 until the draft is complete. Open game 2 and show the locked champions struck through. Try one locked champion only if the disabled state is visible; do not claim a click that the page blocks.

2:05–2:20
"A local GRID scout pack can be opened here without uploading it. The licensed match files stay off the public repository."
Show the file button. End.
