# Ashes of the Machine: plan for a small single-player campaign

Five missions, 10-20 minutes each, Adeptus Mechanicus, on maps the game ships with. Text and portraits first,
voices second. Written 2026-12-25 after the first tests.

## The story in five missions

A Skitarii Marshal and a Magos answer a relay that has been silent for four thousand years. It calls them by name.
Speakers are the game's own portraits (`speaker_marshal`, `speaker_magos`).

| # | Mission | Canvas (map and starting bases) | Play | Ends when | State |
|---|---|---|---|---|---|
| 1 | Dead Signal | Barren Frontline, `c02m02` | Hold off Ork scouts, get an Onager, then attack | Ork HQ destroyed | runs, needs a second wave and tuning |
| 2 | The Foundry Gate | Manufactorum, `c02m13` | Hold the base for 7 minutes against 4 growing waves while an archive is copied | time is up | draft runs |
| 3 | The Sleeper | Necron Ruins, `c02m06` | No waves: push from base to base through a waking tomb. Every pylon left standing wakes another garrison | tomb pylons destroyed | to write |
| 4 | Schism | Manufactorum, `c02m11` (Marshal) | The Magos wants to answer the signal, the Marshal to burn it. AdMech against AdMech, Guard on your side | rival HQ destroyed | to write |
| 5 | Last Transmission | Necron Ruins, `c02m12` (Marshal) | Three sides: you, the Magos's cohort, the Necrons. Let them bleed each other, then take the tower | tower destroyed | to write |

All five maps are desert or hive, the two map sets the test copy on `ai` has, so every mission can be tested there.

Optional extra, after the five work: a sixth mission or a replacement for 3 with the Tyranid pack as the enemy.
It would need the faction plugin installed, so the campaign should not depend on it.

## How it is built

- **Mission spec** (`missions/*.json`): our own words and numbers only: objectives, events, waves, dialogs.
- **Compiler** (`tools/build_mission.py`): takes a shipped mission as canvas, removes its scripting, puts ours in.
- **Campaign file** (`campaigns/ashes.json`) and **plugin** (`plugin/`): adds the campaign to the game's own campaign
  screen as a copy of the tutorial campaign's structure. Order, unlocking, autosaves and the result screen are the
  game's.
- Missions are loaded by the Custom Maps plugin (branch `campaign` of dow4-mods: own texts, dialog folders).

Compiled missions contain game data and stay in `out/` (git-ignored). To share the campaign, the compiler has to run
inside the plugin on the player's own files, as the map recipes already do (step 5).

## What the tests showed (sandbox on `ai`, no window, nobody playing)

| Checked | Result |
|---|---|
| Stock campaign mission started directly | works |
| Own objectives, messages, unit spawns, attack orders, "group is dead", second objective | works |
| Intro cutscene with camera moves, portrait dialogs during play | works; no voice (no clip exists for our lines) |
| Campaign entry, mission 1 won, Continue, mission 2 won, end of campaign | works |
| Autosaves of the campaign | files are written; loading one is not tested |
| Defeat | works |
| Mission 2 at full length | works, but too easy: standing still wins with two squads left |
| Return to the main menu after the last mission | hangs in the sandbox. Its copy of the game lacks a menu scene (`AP_Common`); the same error shows at start-up there without our campaign. Not tested on a full install |

Nobody has played either mission by hand: difficulty, pacing and fun are unknown.

## Steps

1. **Missions 1 and 2 playable.** Second wave and a side objective in 1, wave sizes in 2, Story to Insane difficulty.
   *Then you play both.* This decides whether the rest is worth doing.
2. **Compiler: what missions 3-5 need.** Area triggers ("when units reach ..."), destroy-these-structures objectives,
   patrols and guards, side objectives with a timer, switching a side's AI on and off.
3. **Missions 3, 4, 5.** One at a time: spec, sandbox runs, you play it, tune.
4. **Save, load, defeat, restart**, on a full install. Also what happens to a save when the plugin is removed.
5. **Shareable form.** Move the compiler into the plugin so a release holds no game data.
6. **Voices** (optional). The game looks for a clip named after the dialog line, so the hook point is known; the lines
   could be spoken by the local text-to-speech. Not tried.
7. **A real choice in mission 4** (optional). The game has campaign decisions and flags; not tried.

## Risks

- **Fun and difficulty** can only be judged by a person. It is the largest open cost.
- **Game patches** can change a canvas mission. The compiler should check a fingerprint, as the map recipes do.
- **Finishing the campaign** may count towards the game's own statistics or achievements online. Check before a release.
- **Other mods** that change the campaign screen are untested beside it.
