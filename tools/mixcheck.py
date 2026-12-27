#!/usr/bin/env python3
"""Can the words be understood in the finished mix?  tools/mixcheck.py [m4/fell2 ...]   (after film_sound.py --wav)
Each line is cut out of the mix and of the voice stem; a recogniser hears both. Reported: lines lost in the mix but clear alone."""
import json, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import soundfile as sf
R = Path(__file__).resolve().parent.parent; A = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = [str(R / "tools"), str(R / "story")]
from voicecheck import hear, words, wrong  # noqa: E402
jobs = []
for f in sorted(R.glob("missions/ld_m?.json")):
    for k, d in json.loads(f.read_text())["dialogs"].items():
        if "film" not in d or A and f"{f.stem[3:]}/{k}" not in A: continue
        t = 0
        for sp, text, n in d["lines"]:
            if sp and len(text.split()) > 2: jobs.append((f"{f.stem[3:]}/{k}", k, t, n, text))
            t += n
with tempfile.TemporaryDirectory() as T:
    def one(j):
        i, (tag, k, t, n, text) = j; e = []
        for stem in ("", "_voice"):
            x, r = sf.read(R / f"build/sound/wav/{k}{stem}.wav", start=int(max(0, t - .1) * 48000), frames=int((n + 1.1) * 48000)); p = f"{T}/{i}{stem}.wav"; sf.write(p, x, r); h = hear(p); e.append((wrong(words(text), words(h)), h))
        return tag, t, text, e
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(one, enumerate(jobs)))
films = sorted({r[0] for r in res})
for g in films: q = [r for r in res if r[0] == g]; print(f"{g:15s} {len(q):3d} lines   wrong words: in the mix {100 * sum(r[3][0][0] for r in q) / len(q):3.0f} %   voice alone {100 * sum(r[3][1][0] for r in q) / len(q):3.0f} %")
for tag, t, text, e in res:
    if e[0][0] > .3 and e[0][0] > e[1][0] + .15: print(f"LOST {tag} {t} s | {text} | {e[0][1]}")
