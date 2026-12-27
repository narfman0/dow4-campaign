#!/usr/bin/env bash
# Every shot of a mission's films at several exposures, without anybody there:
#   tools/filmsweep.sh <spec> <run name> [exposure steps, default "0.45 1.2 2.0"]      (PICTURE="2560x720 high", FILMS=intro,seal)
# Opens the workshop (tools/boxlive.sh), takes the middle of each shot, closes the game. Steps are values of Calibration in
# film/Director.cs: higher is brighter. Sheets: ~/dow4-test/film/sweep/<run name>/<film>.jpg, one row per step, one column per shot.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); SPEC=$(realpath "$1"); NAME=$2; STEPS=${3:-0.45 1.2 2.0}
F=$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx/plugins/DoW4Campaign/film; PICS=$HOME/dow4-test/film; OUT=$PICS/sweep/$NAME; rm -rf "$OUT"; mkdir -p "$OUT"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$SPEC")
"$ROOT/tools/boxlive.sh" "$SPEC" "$NAME" 1500 "${PICTURE:-2560x720 high}" & LIVE=$!
trap '"$ROOT/tools/filmlook.sh" quit; wait $LIVE' EXIT
until grep -q "launch" "$HOME/dow4-test/runs/$NAME.log" 2>/dev/null || ! kill -0 $LIVE 2>/dev/null; do sleep 3; done
for _ in $(seq 1 90); do grep -q "mission $ID" "$F/log.txt" 2>/dev/null && break; kill -0 $LIVE 2>/dev/null || exit 1; sleep 4; done
grep -q "mission $ID" "$F/log.txt" || { echo "the mission never loaded"; exit 1; }
sleep 12
python3 - "$SPEC" "${FILMS:-}" <<'PY' > "$OUT/plan.txt"
import json, sys
want = sys.argv[2].replace(",", " ").split()
for name, d in json.load(open(sys.argv[1]))["dialogs"].items():
    if "film" in d and (not want or name in want):
        t = [s["t"] for s in d["film"]["shots"]] + [d["film"]["length"]]
        print(name, *(f"{(a + b) / 2:g}" for a, b in zip(t, t[1:])))
PY
while read -r film times <&3; do
  rows=(); read -ra ts <<< "$times"
  for s in $STEPS; do
    SET="cal $s" WAIT=25 "$ROOT/tools/filmlook.sh" "$SPEC" "$film" "${#ts[@]}" "${ts[@]}" > /dev/null 2>&1 < /dev/null
    pics=(); for t in "${ts[@]}"; do pics+=(-label "$t s" "$PICS/$film-$t.jpg"); done
    magick montage "${pics[@]}" -tile "${#ts[@]}x1" -geometry 480x270+2+2 -background '#222' -fill white "$OUT/$film-$s.jpg" && rows+=("$OUT/$film-$s.jpg")
  done
  magick "${rows[@]}" -append "$OUT/$film.jpg" && echo "$OUT/$film.jpg  (${#ts[@]} shots, rows: $STEPS)"
done 3< "$OUT/plan.txt"
