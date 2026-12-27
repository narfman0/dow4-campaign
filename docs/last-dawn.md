# The Last Dawn

Five missions, Space Marines (Blood Ravens). A campaign of its own, not a sequel to Ashes of the Machine. Written in
`story/` (Python), compiled to `missions/ld_m1..5.json` by `story/last_dawn.py`.

## Premise

The hive world Orison calls for help against Orks. Captain Vael answers with half a company and Chaplain Ossian, the man whose
duty is to find corruption in others. Something under the city has been ringing its bells for a century, and Ossian is the first
to hear words in them. Five missions later Vael gives the order to burn the world he came to save.

It happens in one day and one night: morning, afternoon, dusk, night, and a dawn that is not the sun.

## The rule that makes it gradual: bargains

Missions 1 to 4 each offer one gift through Ossian. It always works, and it is always the easy way out of a hard moment. The
player is never told there is a count. The count (0 to 4) decides:

- how early the light goes and how Ossian talks,
- how many of the player's own squads fall in mission 4,
- which ending mission 5 has.

Nobody is punished by a dice roll: every squad that falls was bought with a gift.

## Missions

| # | Mission | Map (canvas) | Light | Sides | Play | Gift | What is new in the engine |
|---|---|---|---|---|---|---|---|
| 1 | First Light | Slums, `c04m02` | Morning | You and the Guard against Orks | Land in the south-west, fight street by street to the Ork camp in the north-east. An honest war. The bells ring at the end | A broken seal under the chapel: every Ork in one district falls dead | A blast from nowhere |
| 2 | The Dig | Desert Industries, `c04m10` | Afternoon, sun moving all mission | You and loyal AdMech against a rogue forge | Close the excavation. Your ally's squads change sides one by one, in the middle of the line | Ossian "quiets" the rogue Kastelans: they fight for you | Units that change sides |
| 3 | Vespers | No Man's Land, `c00m02` | Dusk, night when the sky opens | You and a brother company against Daemons | Hold until the refugees are through. The brother company goes silent post by post; what comes back from its posts is not Marines | The refugees' prayer: a wounded army healed at once | First Daemons; day turns to night during play |
| 4 | The Shepherd | Desert Industries, `c04m12` | Night | You against Chaos Marines and Daemons | Escort Ossian to the last seal. He opens it. He and one squad per gift fall where they stand, and you fight your own men while the summoning runs | None left to give: Ossian offers Vael the last one himself | The fall, the summoning, two Chaos armies |
| 5 | Last Dawn | Slums again, `c04m02` | Night, then fire | You and the last Guardsmen against Daemons | The streets of mission 1. Hold the landing zone while the fleet burns the city from the north-east, block by block. There are not enough ships | - | Exterminatus: a map that is taken away |

The Orks of mission 1 are real Orks. Chaos is not on screen before mission 3, so the campaign screen should not show it.

Ossian is the Chaplain unit; the Chaos pack's Icon Bearer is that unit's twin. He becomes it in one script action.

## Mission 5 in detail

1. Night. Vael is back in the south-west of the city. The order to burn is already given; the timer is the fleet, not the enemy.
2. Every two minutes a district goes: warning lance, beams, blasts, shaking, then the playable area ends there. Daemons driven
   out of it come down the remaining streets, so each lost block makes the next wave worse.
3. Three transports, more people than room. The player chooses who boards: Guardsmen, refugees or his own squads. Whoever stays
   fights.
4. The last block. The light goes to dawn in the wrong corner of the sky, then white.

| Gifts taken | Ending |
|---|---|
| 0-1 | Vael leaves on the last ship. "Orison is not lost. It is finished." |
| 2-3 | Vael sends the ship and holds the landing zone. The last order is his own coordinates |
| 4 | The bells speak with Vael's voice. The Captain's twin in the pack is the Chaos Lord: the player ends the campaign as the target |

## The films

Every mission opens and closes with a cutscene and has one or two in the middle; about 25 minutes on one way through. They are not made with
the game's own camera moves: `film/` is a small film engine that the campaign plugin loads (`plugin/FilmHost.cs`).

| Part | File |
|---|---|
| Sets: buildings made from numbers (cathedral, rotunda, hive city, basin with gate, causeway, warships, gantries ...) | `film/Shapes.cs`, `story/stage.py` |
| Figures: models of the faction packs, repainted (`tint`), with their own animations | `film/Kit.cs` |
| Lamps, sunshafts, haze, fire, embers, lightning, the rift, the lance from orbit | `film/Items.cs` |
| Shots (camera curve, lens, focus), tracks (any value over time), sun and sky presets, colour grade | `film/Director.cs` |
| Words for writing films: `say`, `shot`, `face`, `over`, `key`, `hit` | `story/stage.py` |

The game's own timeline still carries the lines, the subtitles and the skipping; the film follows its clock.

    story/last_dawn.py [1-5]                                         write the mission files
    tools/filmdraft.sh missions/ld_m4.json fell2 4 10 30 60 90       pictures without the game (Blender): shots and blocking
    tools/boxlive.sh missions/ld_m4.json NAME                        the game with a mission's sets, kept open
    tools/filmlook.sh missions/ld_m4.json fell2 4 10 30 60 90        pictures from it; rebuilds and reloads first (15 s)
    tools/filmlook.sh quit

Rules learned on the way:

- Lamps are worth 4 times their number in the game and the camera is a little more open than the story says (`Gain`, `Calibration`);
  the story's numbers are the ones that look right in the Blender drafts.
- The game darkens unexplored ground by about 1.7 stops and draws units behind walls as flat shapes. Both are full-screen passes
  (`FogOfWarVolume`, `Outline...Volume`); `Director.Overlays` turns them off while a film runs.
- Look at every film in 32:9 as well (`tools/boxlive.sh SPEC NAME 5400 "2560x720 high"`): the lens angle is the vertical one, so a wide
  screen sees twice as much to the sides.
- The map's scenery is not made of ordinary scene objects, so it cannot be hidden. A set needs open ground (`MapGeo.clearance`), or
  goes 60 m below it (crypt, engine hall, vigil).
- Underground sets need `look.reflect` low, or black stone mirrors a sky that is not there.
- Tight close-ups: power armour is 1.7 m wide. `over()` already stands further out than the numbers given to it.

## Sound

Every film has one finished stereo mix and every talk during play one clip; `film/Sound.cs` plays them on the picture's clock, turns the
game's music, atmosphere and battle down while a film runs, and uses the player's cutscene and dialogue sliders.

1. `story/casting.py` says who speaks how. `tools/voice.py cast` makes a clip per voice and mood (kept in `voices/`), `tools/voice.py lines`
   speaks the lines that are new or changed (about 5 s of computing per second of speech), `tools/linecheck.py` lists the ones a speech
   recogniser does not understand. `voices/raw/` holds clips before they were pitched down by hand (vael_order, ossian_calm, ossian_fallen).
2. `story/score.py` says which passage of the game's music plays where. Effects need no list: `tools/film_sound.py` reads bells, lamps,
   lances, the lander, the gate and the blows from the film's own tracks.
3. After changing lines or timing: `for n in 1 2 3 4 5; do tools/build_mission.py missions/ld_m$n.json --out build/missions; done`, then
   `tools/film_sound.py --wav --films m4/fell2 ...` and `tools/mixcheck.py m4/fell2` (are the words understood in the mix). Installing a
   mission says so when a film was changed after its mix.
4. `RUN=<run> SPEED=1 tools/hear.sh out.wav tools/boxtest.sh ... <run> scenes` records what the game plays, silently.

The full mixes hold the game's own recordings: for the owner's machines only, like the compiled missions. `--own` makes the mixes of the
release in `build/sound-own/`: our voices and generated effects only (`tools/own_sounds.py`), no score, the game's music plays on. Python: `~/.cache/clap-venv`, for the
voices `~/.cache/qwen-tts-venv`. Tested in the game with mission 1 (2026-12-27): films identical to the mixes, talks heard.

## Test state (2026-12-27)

- Whole campaign (`tools/boxcampaign.sh campaigns/lastdawn.json cl1 win`): five missions, credits, main menu. Gift flags carry over: mission 4
  counted 3, mission 5 counted 4.
- Every mission also played to a win on its own by the test army; mission 5 to the ending `falls`.
- The release zip (`tools/release.sh`, 0.1.0) installed by itself in the sandbox: all five missions are put together from the game's files;
  whole campaign with its plugins, films and sound (`ZIP=... tools/boxcampaign.sh ... zip3 win`): five wins, credits, main menu, no error in the
  film log. Every shot of 13 of the 25 films looked at with the game's own figures. Tried on Linux (Proton) only, in a test copy that
  has two of the game's biomes, never on a full install or on Windows.
- Not judged by a person yet: difficulty and pacing of the battles; the sound of missions 2-5 inside the game.
