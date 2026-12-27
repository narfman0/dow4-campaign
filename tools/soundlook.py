#!/usr/bin/env python3
"""See a mix:  tools/soundlook.py m4/fell2 ...  -> build/sound/look_<film>.png : levels of each stem, cuts, lines, blows"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent.parent; W, H = 1560, 300; COL = {"music": "#5b9bff", "bed": "#7a7a7a", "fx": "#ff8a3c", "voice": "#57d977"}
for tag in sys.argv[1:]:
    m, k = tag.split("/"); d = json.loads((R / f"missions/ld_{m}.json").read_text())["dialogs"][k]; f = d["film"]; L = f["length"]; X = lambda t: 40 + t / L * (W - 50)
    im = Image.new("RGB", (W, H), "#111"); g = ImageDraw.Draw(im); Y = lambda v: 20 + (-v - 5) / 60 * (H - 60)
    for v in range(-10, -61, -10): g.line([40, Y(v), W - 10, Y(v)], fill="#2a2a2a"); g.text((4, Y(v) - 6), str(v), fill="#888")
    for s in f["shots"]: g.line([X(s["t"]), 20, X(s["t"]), H - 40], fill="#333")
    for h in f.get("hits", []): g.line([X(h[0]), 14, X(h[0]), H - 40], fill="#c33", width=2)
    t = 0
    for sp, _, n in d["lines"]:
        if sp: g.rectangle([X(t), H - 36, X(t + n) - 2, H - 24], fill="#285"); g.text((X(t) + 2, H - 36), sp[8:16], fill="#fff")
        t += n
    for s in range(0, L, 5): g.text((X(s) - 4, H - 18), str(s), fill="#aaa")
    for b, c in list(COL.items()) + [("", "#ffffff")]:
        x, r = sf.read(R / f"build/sound/wav/{k}{'_' + b if b else ''}.wav"); h = r // 5; e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h * 2) ** 2).mean(1)) + 1e-4)
        g.line([(X(i / 5 + .1), Y(max(-64, min(-5, v)))) for i, v in enumerate(e)], fill=c, width=1 if b else 2)
    g.text((44, 2), f"{tag}   white: mix  blue: music  grey: place  orange: effects  green: voices  red: blows", fill="#ddd"); im.save(R / f"build/sound/look_{k}.png")
