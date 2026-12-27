#!/usr/bin/env python3
"""Do the clips of one character sound like one person?  tools/voicelike.py vael [ossian ...]  (~/.cache/qwen-tts-venv/bin/python)
Likeness of every clip and take to the character's calm clip, by the voice model's own speaker encoder (same person: near 1)."""
import glob, sys
from pathlib import Path
import torch
sys.path.insert(0, str(Path(__file__).resolve().parent)); from voice import V, model  # noqa: E402
m = model("Base"); emb = lambda f: torch.nn.functional.normalize(m.create_voice_clone_prompt(ref_audio=f, x_vector_only_mode=True)[0].ref_spk_embedding.float().flatten(), dim=0)
for who in sys.argv[1:]:
    base = emb(str(V / f"{who}_calm.wav"))
    for f in sorted(glob.glob(str(V / f"{who}_*.wav"))): print(f"{Path(f).name:28s} {float(emb(f) @ base):.3f}", flush=True)
