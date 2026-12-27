#!/usr/bin/env python3
"""A compiled mission without the game's data in it:  tools/mission_patch.py <out/mission folder> <dest folder>

A mission is one of the game's own missions (its canvas) with our changes. This writes only the changes, as patch.json; the CustomMaps
plugin applies them to the player's own copy of the canvas when the game starts (CustomMaps/MissionPatch.cs, same format). Everything
else in the folder (texts, dialogs, timelines, films) is ours and is copied.

A patch node is one of
  {"=": value}                      this value, written by us
  {"o": {key: node}, "-": [key]}    the canvas' object with some keys changed or added (at the end), others removed
  {"l": [n, [from, to], {"@": n, "p": node}, {"=": value}]}   a list: canvas entry n, entries from..to, entry n changed, our own
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUMP = ROOT.parent / "dow4-mods" / "dumps" / "build-27447005"
PARTS = {"scenario": "scenarios", "battlefield": "battlefields", "battleplan": "battleplans"}
text = lambda o: json.dumps(o, sort_keys=True, ensure_ascii=False)
same = lambda a, b: json.dumps(a) == json.dumps(b)  # order of keys counts, and 1 is not 1.0 or true


def diff(a, b):
    """what turns a into b; None = nothing"""
    if same(a, b):
        return None
    if isinstance(a, dict) and isinstance(b, dict):
        kept = [k for k in a if k in b]
        if list(b)[:len(kept)] == kept and a.get("$type") == b.get("$type"):
            node = {"o": {k: diff(a[k], v) if k in a else {"=": v} for k, v in b.items() if k not in a or not same(a[k], v)}}
            gone = [k for k in a if k not in b]
            return {**node, **({"-": gone} if gone else {})}
    if isinstance(a, list) and isinstance(b, list):
        at, ids = {}, {}
        for i, x in enumerate(a):
            at.setdefault(json.dumps(x), i)
            if isinstance(x, dict) and "SUID" in x:
                ids.setdefault(x["SUID"], i)
        out = []
        for n, x in enumerate(b):
            i = n if n < len(a) and same(a[n], x) else at.get(json.dumps(x))
            if i is not None:
                last = out[-1] if out else None
                if isinstance(last, list) and last[1] == i - 1:
                    last[1] = i
                else:
                    out.append([i, i])
                continue
            i = ids.get(x["SUID"]) if isinstance(x, dict) and "SUID" in x else n if n < len(a) and isinstance(x, (dict, list)) and type(a[n]) is type(x) else None
            p = diff(a[i], x) if i is not None else None
            out.append({"@": i, "p": p} if p and "=" not in p else {"=": x})
        return {"l": [x[0] if isinstance(x, list) and x[0] == x[1] else x for x in out]}
    return {"=": b}


def apply(a, p):
    if p is None:
        return a
    if "=" in p:
        return p["="]
    if "o" in p:
        out = {k: apply(v, p["o"].get(k)) for k, v in a.items() if k not in p.get("-", [])}
        return {**out, **{k: v["="] for k, v in p["o"].items() if k not in a}}
    out = []
    for x in p["l"]:
        out += [a[x]] if isinstance(x, int) else a[x[0]:x[1] + 1] if isinstance(x, list) else [x["="] if "=" in x else apply(a[x["@"]], x["p"])]
    return out


def ours(p):
    """every value of the patch that we wrote ourselves"""
    if isinstance(p, dict):
        for k, v in p.items():
            if k == "=":
                yield v
            else:
                yield from ours(v)
    elif isinstance(p, list):
        for v in p:
            yield from ours(v)


def main():
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    canvas = json.loads((src / "meta.json").read_text())["source"]
    patch, was = {"canvas": canvas}, 0
    for name, kind in PARTS.items():
        a, b = json.loads((DUMP / kind / f"{canvas}.json").read_text()), json.loads((src / f"{name}.json").read_text())
        p = diff(a, b)
        assert same(apply(a, p), b), f"{src.name}: the patch does not give back {name}"
        patch[name] = p
        # nothing longer than a name may be the canvas' own
        whole = {text(x) for x in walk(a) if len(text(x)) > 200}
        copied = [v for v in ours(p) for x in walk(v) if len(text(x)) > 200 and text(x) in whole]
        assert not copied, f"{src.name}: {name} still copies the game: {text(copied[0])[:300]}"
        was += len(json.dumps(b))
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(*(f"{n}.json" for n in PARTS)))
    (dest / "patch.json").write_text(json.dumps(patch, ensure_ascii=False, separators=(",", ":")))
    print(f"{src.name}: {was // 1024} KB of mission -> {(dest / 'patch.json').stat().st_size // 1024} KB of our changes to {canvas}")


def walk(o):
    yield o
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        yield from walk(v)


if __name__ == "__main__":
    main()
