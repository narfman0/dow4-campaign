# Sandbox runs, 2026-12-25

On `ai`, no window, nobody playing (player 1 stands still, its units defend themselves). Results in `~/dow4-test/runs/<run>`.

| Run | What | Result |
|---|---|---|
| cp-01 | stock mission `c02m02` started directly; dump of all battle plans and dialogs | runs, cutscene and dialog play |
| cp-04 | mission 1, no dialogs yet (hook failed) | objectives, message, wave, second objective, Victory |
| cp-05 | same | dialogs still silent: timeline files need an `ig_`/`bs_` name |
| cp-06 | mission 1 with cutscene and dialogs | everything shows ([pictures](img/m01.jpg)); won by the test trigger at 120 s |
| cp-07 | campaign from the campaign screen | mission 1 won, Continue, mission 2 won, campaign ends; then the menu does not load (sandbox lacks `AP_Common`) |
| cp-08 | mission 1, own headquarters removed at 120 s | Defeat |
| cp-09 | mission 2 at full length, no test trigger, game speed 3 | all 4 waves come, won at 7:00 ([pictures](img/m02.jpg)) with two squads left |

What cp-09 says about mission 2: a player who does nothing still wins. The waves have to grow.

"Won by the test trigger" means the run ends itself: nobody has destroyed the Ork base in mission 1.
