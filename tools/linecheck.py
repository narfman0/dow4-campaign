#!/usr/bin/env python3
"""Was every line spoken as written?  tools/linecheck.py [share of wrong words that counts as bad, default .25] [--drop]
Two recognisers listen; the better one counts. Results are remembered in build/linecheck.json. --drop deletes the bad takes, so that
"SEED=8 tools/voice.py lines" speaks them again.   (~/.cache/clap-venv/bin/python)"""
import difflib, glob, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import soundfile as sf
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "tools"), str(R / "story")]
from casting import spoken  # noqa: E402
from voice_files import line_file  # noqa: E402
from voicecheck import hear  # noqa: E402
NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "6": "six", "9": "nine", "11": "eleven", "19": "nineteen", "39": "thirty nine", "100": "a hundred", "101": "a hundred and one", "104": "a hundred and four", "200": "two hundred", "600": "six hundred", "900": "nine hundred"}
words = lambda s: " ".join(NUM.get(w, w) for w in re.findall(r"[a-z0-9]+", s.lower().replace("'", "").replace("-", " ").replace(",", "") if not re.search(r"\d,\d", s) else re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")))).split()
def wrong(a, b): m = difflib.SequenceMatcher(None, a, b, False); return 1 - sum(x.size for x in m.get_matching_blocks()) * 2 / max(1, len(a) + len(b))
mem = R / "build/linecheck.json"; seen = json.loads(mem.read_text()) if mem.exists() else {}; todo = {}
for f in sorted(glob.glob(str(R / "missions/ld_m?.json"))):
    for name, d in json.loads(Path(f).read_text())["dialogs"].items():
        for sp, text, n in d["lines"]:
            k = spoken(sp, text, name) if sp else (None,) * 3
            if k[0] and k[2]: todo[k] = (Path(f).stem[3:] + "/" + name, n)
def one(k):
    p = line_file(*k)
    if not p.exists(): return None
    key = f"{p.stem}:{p.stat().st_mtime_ns}"
    if key not in seen:
        t = [hear(str(p), m) for m in ("Systran/faster-whisper-small", "Systran/faster-distil-whisper-small.en")]; e = [wrong(words(k[2]), words(x)) for x in t]; i = e.index(min(e)); seen[key] = [round(e[i], 3), t[i], sf.info(str(p)).duration]
    return seen[key]
with ThreadPoolExecutor(3) as ex: res = list(ex.map(one, todo))
mem.write_text(json.dumps(seen)); lim = next((float(a) for a in sys.argv[1:] if a[0] in ".0"), .25); done = [r for r in res if r]
print(len(done), "of", len(todo), "lines recorded; wrong words on average %.1f %%" % (100 * sum(r[0] for r in done) / max(1, len(done))))
for k, r in zip(todo, res):
    if not r: continue
    pace = len(k[2].split()) / r[2]; bad = r[0] > lim; odd = pace < .9 and len(k[2].split()) > 2 or pace > 4.6
    if bad or odd: print(f"{'BAD ' if bad else 'pace'} {todo[k][0]:14s} {k[0]}/{k[1]} {r[0]:.2f} {r[2]:.1f} s {pace:.1f} w/s | {k[2]} | {r[1]}")
    if (bad or odd) and "--drop" in sys.argv: line_file(*k).unlink()
