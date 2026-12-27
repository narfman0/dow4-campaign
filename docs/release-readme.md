# The Last Dawn @VERSION@

A single-player campaign for Dawn of War IV: five missions, one day and one night on the hive world Orison, with 25 cutscenes. Your
choices are counted, and they decide the ending.

**Experimental.** Automated runs have finished it from the first mission to the last; nobody has played it by hand yet, so the difficulty is a guess.

## Install

1. Install the **DoW4 BepInEx Pack** from Nexus Mods and start the game once.
2. Unpack this zip into the folder that holds `DawnOfWar4.exe`.
3. Start the game. "The Last Dawn" is on the campaign screen.

It brings its own copies of three plugins: DoW4 Custom Maps, DoW4 Factions and DoW4 Campaign. If you have them already, they are
replaced by the versions this campaign was tested with.

To remove it: delete `DoW4Campaign`, and the five `*_LastDawn_m*` folders in `DoW4CustomMaps/maps`, from `BepInEx/plugins`.
DoW4 Factions also adds Chaos and Daemons to the skirmish lobby; delete `DoW4Factions` too if you do not want them.

## What is in it, and what is not

Everything here was made for this campaign: scripts, story, sets, lamps, voices (synthetic; no real person is imitated) and effects.
Nothing of the game is included. The missions are stored as changes to five of the game's own missions and are put together from your
copy when the game starts. The figures and the music are your game's own too. So Chaos and the Daemons wear the models of the
factions whose rules they use.

A mission is only built on the version of the game it was made for (Patch 2). After a game update it may be missing until there is a
new download; `BepInEx/LogOutput.log` then says so.

The plugins read sound with [NVorbis](https://github.com/NVorbis/NVorbis) by Andrew Ward (MIT, `NVorbis-LICENSE.txt`).

Source, licence (MIT) and how it was made: https://github.com/narfman0/dow4-campaign

Unofficial fan project, not affiliated with or endorsed by Games Workshop or KING Art Games. Warhammer 40,000 and Dawn of War are
trademarks of Games Workshop; Dawn of War IV is by KING Art Games.
