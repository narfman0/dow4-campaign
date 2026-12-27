# DoW4 campaigns: The Last Dawn, Ashes of the Machine

Two small single-player campaigns for Dawn of War IV, made of our own scripted missions on the game's maps and started from the
game's own campaign screen. With them: a mission compiler, a small film engine for cutscenes, and the tools that voice and mix them.

![Ashes of the Machine: cutscenes](docs/img/campaign.jpg)

**Watch a cutscene:** [Ossian's fall](https://narfman0.github.io/dow4-campaign/) (2 minutes, with sound). **Spoilers:** it is the turning point of
The Last Dawn, from mission 4.

| Campaign | Missions | |
|---|---|---|
| **The Last Dawn** | 5, Space Marines | One day and one night on the hive world Orison. 25 cutscenes with sets, lights, voices and score; bargains that decide the ending. [docs/last-dawn.md](docs/last-dawn.md) (spoilers) |
| **Ashes of the Machine** | 3, Adeptus Mechanicus | A relay that has been silent for four thousand years calls by name. Text and portraits. [docs/plan.md](docs/plan.md), [docs/tests.md](docs/tests.md) |

**Status:** experimental. Both campaigns run from the first mission to the last in automated tests; nobody has played them by hand yet,
so difficulty and pacing are guesses. The sound of The Last Dawn has been checked inside the game for mission 1 only.

## No ready-made download

This repository holds only what we made: code, mission specs, story, reference clips of the voices, and textures drawn by scripts.
**It does not hold, and there is no release with:**

- compiled missions: they are built on the game's own missions and contain its data,
- finished sound mixes: they use the game's music and effects,
- the figures in the films: they are converted from other games' models.

Those are made on your own machine from games you own, and must not be passed on. A version that is simple to install needs the
compiler to run inside the plugin, on the player's own files. That does not exist yet.

## What is where

| Folder | |
|---|---|
| `missions/`, `campaigns/` | Mission specs and campaign files |
| `story/` | The Last Dawn as Python: scenes, lines, shots, casting, music cues; writes `missions/ld_m*.json` |
| `film/` | The film engine: sets made from numbers, lamps, haze, camera, colour, sound |
| `plugin/` | BepInEx plugin that adds the campaigns to the campaign screen |
| `tools/` | Compiler, Blender drafts, voices, sound mixer, automated test runs |
| `voices/` | Reference clips, generated with Qwen3-TTS from written descriptions; no real person is imitated |

## Building

The scripts expect our folder layout, a Linux machine and your own copy of the game:

- [dow4-custom-maps](https://github.com/narfman0/dow4-custom-maps) as `../dow4-mods`, with a dump of the game's scenarios and the
  game's BepInEx assemblies in `ref/`, and a second checkout of it as `../dow4-mods-campaign`
- [dow4-factions](https://github.com/narfman0/dow4-factions) as `../dow4-factions`, and the packs The Last Dawn uses:
  [chaos](https://github.com/narfman0/dow4-chaos), [daemons](https://github.com/narfman0/dow4-daemons). For its full version also
  [inquisition](https://github.com/narfman0/dow4-inquisition) and [sisters](https://github.com/narfman0/dow4-sisters), with models built
- sound effects for the mixes: ours come from the generator of a project that is not public yet; point `OWN_SFX` at a folder with your
  own `.ogg` files under the names in `tools/own_sounds.py`

There are two versions of The Last Dawn. The **release** (`tools/release.sh`) holds only what we made: missions are stored as changes to
the game's own missions and put together on the player's machine, the films borrow the game's figures and leave its music playing. The
**full** one (`tools/package.sh`) has converted models, faction voices and a score cut from the game's music, and stays on our machines.

```bash
tools/build.sh                                   # the plugins (.NET 9 SDK)
tools/build_mission.py missions/m01.json         # compile a mission into out/ (contains game data: never publish)
tools/boxtest.sh missions/m01.json NAME win      # build and run one mission in a windowless copy of the game
tools/boxcampaign.sh campaigns/ashes.json NAME   # run a campaign from its first mission to its end
tools/batch.sh "boxtest.sh ..." "..."            # several runs in one hold of the shared sandbox
tools/release.sh campaigns/lastdawn.json 0.1.0   # the zip that may be shared, into dist/ (run tools/film_sound.py --own first)
tools/package.sh campaigns/lastdawn.json         # the full zip for your own game folder; not for sharing
```

## Licence

Our code, text, textures and voice clips: MIT, see [LICENSE](LICENSE).

Unofficial fan project, not affiliated with or endorsed by Games Workshop or KING Art Games. Warhammer 40,000 and Dawn of War are
trademarks of Games Workshop; Dawn of War IV is by KING Art Games. Pictures show the game.
