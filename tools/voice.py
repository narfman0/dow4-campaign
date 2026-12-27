#!/usr/bin/env python3
"""Voices for the campaign, made from written descriptions (no real person is imitated):
  tools/voice.py cast  [who ...]      a reference clip per character and mood -> voices/<who>_<mood>.wav; also vael_order; TAKES=3 makes .take1, .take2 to choose from (kept in git: they ARE the cast)
  tools/voice.py lines [missions/...] every spoken line -> voices/lines/<hash>.wav; only what is missing or changed
Run with ~/.cache/qwen-tts-venv/bin/python. Model: Qwen3-TTS 1.7B (Apache 2.0): VoiceDesign makes the reference, Base speaks with it."""
import glob
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "story"), str(ROOT / "tools")]
import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from casting import CAST, spoken  # noqa: E402
from voice_files import line_file  # noqa: E402

V = ROOT / "voices"
(V / "lines").mkdir(parents=True, exist_ok=True)
torch.set_num_threads(int(os.environ.get("THREADS", "11")))


def model(kind):
    from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", device_map="cpu", dtype=getattr(torch, os.environ.get("DTYPE", "float32")), attn_implementation="sdpa")


def all_lines(files):
    seen = {}
    for f in files:
        spec = json.load(open(f))
        for name, d in spec["dialogs"].items():
            for sp, text, _ in d["lines"]:
                if sp:
                    who, mood, say = spoken(sp, text, name)
                    if who and say:
                        seen[(who, mood, say)] = f"{Path(f).stem}/{name}"
    return seen


if __name__ == "__main__":
    if sys.argv[1] == "cast":
        m = model("VoiceDesign")
        for who, c in CAST.items():
            for mood, (how, text) in c["moods"].items():
                if len(sys.argv) > 2 and who not in sys.argv[2:] and f"{who}_{mood}" not in sys.argv[2:]:
                    continue
                for take in range(int(os.environ.get("TAKES", "1"))):
                    if take == 0 and (V / f"{who}_{mood}.wav").exists() and not os.environ.get("AGAIN"):
                        continue
                    torch.manual_seed(100 + take)
                    t = time.time()
                    w, r = m.generate_voice_design(text=text, instruct=f"{c['voice']} {how}", language="English")
                    f = V / (f"{who}_{mood}.wav" if take == 0 else f"{who}_{mood}.take{take}.wav")
                    sf.write(f, w[0], r)
                    print(f.name, f"{len(w[0]) / r:.1f} s in {time.time() - t:.0f} s", flush=True)
    else:
        want = all_lines(sys.argv[2:] or sorted(glob.glob(str(ROOT / "missions/ld_m*.json"))))
        todo = [k for k in want if not line_file(*k).exists()]
        print(len(want), "lines,", len(todo), "to speak", flush=True)
        if todo:
            # spoken in batches: reading the model from memory is what takes the time, and a batch reads it once for all its lines
            m, prompts, size = model("Base"), {}, int(os.environ.get("BATCH", "8"))
            parts = []  # lines of about one length together, and no more words at once than memory holds (8 long lines took 11 GB)
            for i in range(0, len(todo), size * 4):
                for k in sorted(todo[i:i + size * 4], key=lambda k: len(k[2].split())):
                    if i == 0 and not parts or len(parts[-1]) >= size or (len(parts[-1]) + 1) * len(k[2].split()) > 64 or parts[-1][0] not in todo[i:i + size * 4]:
                        parts.append([])
                    parts[-1].append(k)
            for part in parts:
                for who, mood, _ in part:
                    if (who, mood) not in prompts:
                        prompts[who, mood] = m.create_voice_clone_prompt(ref_audio=str(V / f"{who}_{mood}.wav"), ref_text=CAST[who]["moods"][mood][1])
                torch.manual_seed(int(os.environ.get("SEED", "7")))
                t = time.time()
                w, r = m.generate_voice_clone(text=[k[2] for k in part], language=["English"] * len(part), voice_clone_prompt=[prompts[k[0], k[1]][0] for k in part],
                                              max_new_tokens=int(12.5 * (4 + max(len(k[2].split()) for k in part) / 1.3)))
                for (who, mood, text), x in zip(part, w):
                    sf.write(line_file(who, mood, text), x, r)
                    print(line_file(who, mood, text).stem, who, mood, f"{len(x) / r:.1f} s:", text[:70], flush=True)
                print(f"-- {sum(len(x) for x in w) / r:.0f} s of speech in {time.time() - t:.0f} s", flush=True)
