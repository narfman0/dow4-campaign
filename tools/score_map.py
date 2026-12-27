#!/usr/bin/env python3
"""Moods along every piece of the game's score, to choose music for a scene:  tools/score_map.py [mood]   (~/.cache/clap-venv/bin/python)
Writes build/score_map.json: 12 s windows every 6 s with loudness and how well they fit each mood."""
import glob, json, os, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; F = ROOT / "build/score_map.json"; MUSIC = Path(os.environ.get("DOW4_MUSIC", ROOT / "../dow4-summoning/assets/music"))
MOODS = {"sacred": "solemn sacred choir and slow strings in a cathedral, reverent and noble", "warm": "gentle melancholic strings, tender and human, quiet sadness", "dread": "quiet dark ambient drone, creeping dread, unsettling horror film score", "tension": "slow building suspense, low strings pulsing, ominous tension",
         "doom": "massive apocalyptic orchestral climax with choir, brass and huge drums", "battle": "fast aggressive battle music with drums and brass", "heroic": "heroic noble military fanfare with brass, triumphant", "grief": "slow elegy, mournful solo melody, tragic loss", "desert": "exotic desert ambience, mysterious ancient tomb music", "machine": "mechanical industrial rhythmic music, metallic percussion"}
if not F.exists():
    import torch, soundfile as sf
    from transformers import ClapModel, ClapProcessor
    N = "laion/larger_clap_general"; M = ClapModel.from_pretrained(N).eval(); P = ClapProcessor.from_pretrained(N); torch.set_num_threads(8)
    nz = lambda x: torch.nn.functional.normalize(getattr(x, "pooler_output", x), dim=-1); out = []
    with torch.no_grad():
        T = nz(M.get_text_features(**P(text=list(MOODS.values()), return_tensors="pt", padding=True)))
        for f in sorted(glob.glob(str(MUSIC / "*.wav"))):
            x, r = sf.read(f, dtype="float32"); m = x.mean(1); at = [s for s in range(0, max(1, int(len(m) / r) - 8), 6)]; seg = [m[s * r:(s + 10) * r] for s in at]
            S = torch.cat([nz(M.get_audio_features(**P(audio=seg[i:i + 16], sampling_rate=48000, return_tensors="pt"))) @ T.T for i in range(0, len(seg), 16)])
            for s, g, v in zip(at, seg, S.tolist()): out.append({"f": Path(f).stem, "t": s, "db": round(20 * float(np.log10(np.sqrt((g ** 2).mean()) + 1e-6)), 1), **{k: round(q, 3) for k, q in zip(MOODS, v)}})
            print(Path(f).stem, len(at), flush=True)
    F.parent.mkdir(exist_ok=True); F.write_text(json.dumps(out))
D = json.loads(F.read_text()); base = {k: np.array([d[k] for d in D]) for k in MOODS}
for k in sys.argv[1:] or MOODS:
    z = (base[k] - base[k].mean()) / base[k].std() - .5 * np.mean([(base[j] - base[j].mean()) / base[j].std() for j in MOODS if j != k], axis=0); print(f"\n{k}:"); n = {}
    for i in z.argsort()[::-1]:
        d = D[i]
        if n.get(d["f"], 0) < 3: n[d["f"]] = n.get(d["f"], 0) + 1; print(f"  {z[i]:.1f} {d['f']:32s} {d['t']:4d} s  {d['db']:.0f} dB")
        if sum(n.values()) >= 9: break
