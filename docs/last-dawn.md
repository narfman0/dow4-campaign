# The Last Dawn

Five missions, Space Marines (Blood Ravens). Draft of 2026-12-26: names, lines and numbers are first guesses.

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

## What has to be built

| Piece | State |
|---|---|
| Chaos factions on mission slots (`slotPacks`) | written, not run |
| Cues: preset, sun angle, open to other plugins (`cues`) | written, not run. The summoning's fog, glow and colour come from the separate summoning demo, which can listen for a cue |
| A squad that falls (`turn`), units that change sides (`possess`) | written, not run |
| Bombardment, camera shake, fade, shrinking map | written, not run |
| Counting gifts across missions (campaign flags) | the game has it; not in our compiler, not tried in an own campaign |
| Chaos Marines in mission 5's city | that map has no fourth player; needs a slot added, as the 8-player maps do |
| Guard in missions 1 and 5 | the canvas has a Guard slot with no units of its own; scripted spawns |

Test mission for the first four rows: `missions/t1.json`.

## Open questions

1. Ossian as the traitor, or somebody less obvious?
2. Is the "Captain falls" ending welcome, or should the player's hero stay clean?
3. Relation to Ashes of the Machine: separate campaign (as written), or its sequel?
