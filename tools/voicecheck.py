#!/usr/bin/env python3
"""What a voice clip is like, for somebody who cannot hear it:  tools/voicecheck.py voices/*.wav
pitch (median, spread), pace, how even the level is, and what two speech recognisers understand."""
import difflib
import json
import re
import subprocess
import sys

import numpy as np
import soundfile as sf


def pitch(x, r):
    n, h, out = int(.05 * r), int(.02 * r), []
    lim = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - n, h):
        w = x[i:i + n] * np.hanning(n)
        if np.sqrt((x[i:i + n] ** 2).mean()) < lim:
            continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]
        lo, hi = int(r / 320), int(r / 45)
        k = lo + int(a[lo:hi].argmax())
        if a[k] > .45 * a[0]:
            out.append(r / k)
    return np.array(out or [0])


def hear(f, model="Systran/faster-whisper-small"):
    r = subprocess.run(["curl", "-s", "-m", "90", "http://srv:8000/v1/audio/transcriptions", "-F", "model=" + model, "-F", "language=en", "-F", "file=@" + f], capture_output=True, text=True).stdout
    try:
        return json.loads(r)["text"].strip()
    except Exception:
        return "?? " + r[:80]


NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "6": "six", "9": "nine", "11": "eleven", "19": "nineteen", "39": "thirty nine", "100": "a hundred", "101": "a hundred and one", "104": "a hundred and four", "200": "two hundred", "600": "six hundred", "900": "nine hundred"}
words = lambda s: " ".join(NUM.get(w, w) for w in re.findall(r"[a-z0-9]+", s.lower().replace("'", "").replace("-", " ").replace(",", "") if not re.search(r"\d,\d", s) else re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")))).split()
def wrong(a, b): m = difflib.SequenceMatcher(None, a, b, False); return 1 - sum(x.size for x in m.get_matching_blocks()) * 2 / max(1, len(a) + len(b))


if __name__ == "__main__":
    for f in sys.argv[1:]:
        x, r = sf.read(f)
        x = x.mean(1) if x.ndim > 1 else x
        p, t = pitch(x, r), hear(f)
        print(f"{f.split('/')[-1]:24s} {len(x) / r:5.1f} s  pitch {np.median(p):4.0f} Hz ({np.percentile(p, 10):.0f}-{np.percentile(p, 90):.0f})  {len(t.split()) / (len(x) / r):.1f} words/s  {t}")
