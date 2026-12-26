#!/usr/bin/env bash
# Build one mission and run it in the windowless sandbox:  tools/boxtest.sh <spec> <run name> [win|lose|none] [seconds] [shot interval]
# Needs dow4-mods beside this repository (plugin builds, tools/boxrun.sh) and the isolated Steam (steam-isolated.sh start).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; MAIN=$ROOT/../dow4-mods; SPEC=$(realpath "$1"); NAME=$2; END=${3:-none}
B=${DOW4_BOX:-$HOME/dow4-test/box1}/game/DawnOfWar4/BepInEx; ARGS=(); [ "$END" = none ] || ARGS=(--test "$END")
# one sandbox for every session on this machine: wait for a run that is going, and leave a gap for a queued one
busy() { pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null; }
while busy; do sleep 5; done
# the sandbox is shared: leave it with the main checkout's plugins and none of our missions
clean() { rm -rf "$B/plugins/DoW4Campaign" "$B"/plugins/DoW4CustomMaps/maps/*_Ashes_m*; cp "$MAIN/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"; cp "$MAIN/build/AutoPlay/DoW4AutoPlay.dll" "$B/plugins/DoW4AutoPlay/"; }
trap clean EXIT
python3 "$ROOT/tools/build_mission.py" "$SPEC" "${ARGS[@]}"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$SPEC")
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"
rsync -a --delete "$ROOT/out/$ID/" "$B/plugins/DoW4CustomMaps/maps/$ID/"
"$MODS/tools/boxrun.sh" "$NAME" "{\"scenario\":\"$ID\",\"seconds\":${4:-170},\"maxSeconds\":900,\"shotEvery\":${5:-8},\"untilFinished\":true,\"speed\":${SPEED:-1}}"
O=$HOME/dow4-test/runs/$NAME; cp "$B/dumps/CustomMaps/custommaps.log" "$O/"
grep -E "phase Running|screen|result|phase Quitting" "$O/autoplay.log" || true
grep -E "text:|FAILED|-error" "$O/custommaps.log" | cut -c14-240 || true
grep -a "player_match_outcome" "$O/Player.log" | tail -1 | cut -c1-300 || true
