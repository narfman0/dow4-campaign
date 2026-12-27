#!/usr/bin/env python3
"""Install the film engine and what a mission's films need:  tools/film_assets.py <film.json> [...] <plugins/DoW4Campaign/film>"""
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_mission import model_file  # noqa: E402
from sound_key import sound_key  # noqa: E402

CLEAN = bool(os.environ.get("CLEAN"))  # only what may be passed on: our own sound, no converted figures (film/Stand.cs then borrows the game's)
*films, dest = map(Path, sys.argv[1:])
(dest / "assets" / "tex").mkdir(parents=True, exist_ok=True)
put = lambda a, b: None if b.exists() and b.stat().st_mtime >= a.stat().st_mtime and b.stat().st_size == a.stat().st_size else shutil.copy2(a, b)
put(ROOT / "build" / "film" / "NVorbis.dll", dest / "NVorbis.dll")
put(ROOT / "build" / "film" / "DoW4Film.dll", dest / "DoW4Film.dll")
if os.environ.get("LISTEN"):  # tools/hear.sh: this run is recorded, see film/Sound.cs
    (dest / "listen").touch()
else:
    (dest / "listen").unlink(missing_ok=True)
for f in films:  # the mixes of tools/film_sound.py, one folder per mission
    src = ROOT / "build" / ("sound-own" if CLEAN else "sound") / f.resolve().parent.name
    if (src / "index.json").exists():
        made = json.loads((src / "index.json").read_text())["made"]
        for name, film in json.loads(f.read_text())["films"].items():
            if made.get(name) != sound_key(film):
                print(f"SOUND IS OUT OF STEP: {name} of {src.name} was changed after its mix; run tools/film_sound.py")
    else:
        print(f"no sound for {src.name}: tools/film_sound.py makes it (build/sound)")
    if src.is_dir():
        (dest / "sound" / src.name).mkdir(parents=True, exist_ok=True)
        for p in src.iterdir():
            put(p, dest / "sound" / src.name / p.name)
for p in (ROOT / "film" / "assets" / "tex").iterdir():
    put(p, dest / "assets" / "tex" / p.name)
put(ROOT / "film" / "assets" / "standins.json", dest / "assets" / "standins.json")
if CLEAN:
    shutil.rmtree(dest / "assets" / "models", ignore_errors=True)
models = set() if CLEAN else {i["model"] for f in films for s in json.loads(f.read_text())["sets"].values() for i in s["items"] if "model" in i}
for m in sorted(models):
    to = dest / "assets" / "models" / f"{m}.tyrm"
    to.parent.mkdir(parents=True, exist_ok=True)
    put(model_file(m), to)
print(f"film engine and {len(models)} models: {', '.join(sorted(models))}")
