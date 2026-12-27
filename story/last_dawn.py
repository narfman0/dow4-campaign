#!/usr/bin/env python3
"""Write the five missions of The Last Dawn from story/m*.py:  story/last_dawn.py [1-5 ...]  -> missions/ld_m<n>.json"""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from casting import NAMES  # noqa: E402
for n in sys.argv[1:] or [str(i) for i in range(1, 6) if (HERE / f"m{i}.py").exists()]:
    spec = importlib.import_module(f"m{n}").mission()
    said = {l[0] for d in spec["dialogs"].values() for l in d["lines"]}
    spec["speakers"] = {k: v for k, v in NAMES.items() if k in said}
    (HERE.parent / "missions" / f"ld_m{n}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    films = {k: d["film"]["length"] for k, d in spec["dialogs"].items() if "film" in d}
    print(f"mission {n}: {len(spec['events'])} events, {sum(len(s['items']) for s in spec['sets'].values())} scene items, films {films}")
