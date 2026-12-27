#!/usr/bin/env bash
# Build one mission and run it in the windowless sandbox:  tools/boxtest.sh <spec> <run name> [win|lose|play|scenes|ai|none] [seconds] [shot interval]
# Fast start and game speed 5 (SPEED=1 for normal speed, e.g. to look at a cutscene); [seconds] is game time.
# Needs dow4-mods beside this repository (plugin builds, tools/boxrun.sh) and the isolated Steam (steam-isolated.sh start).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; MAIN=$ROOT/../dow4-mods; SPEC=$(realpath "$1"); NAME=$2; END=${3:-none}
ARGS=(); [ "$END" = none ] || ARGS=(--test "$END")
[ -z "${FLAGS+x}" ] || ARGS+=(--flags "$FLAGS")   # FLAGS=gift1,gift2 (or empty): campaign flags that count as set
UNTIL=true; [ "$END" != scenes ] || UNTIL=false  # AutoPlay takes a long cutscene for the end of the match
. "$ROOT/tools/box.sh"; take_box; trap leave_box EXIT
python3 "$ROOT/tools/build_mission.py" "$SPEC" "${ARGS[@]}"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$SPEC")
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"
rsync -a --delete "$ROOT/out/$ID/" "$B/plugins/DoW4CustomMaps/maps/$ID/"
rm -rf "$B/plugins/DoW4Campaign/film/cmd"; STAGE=$ROOT/out/$ID/stage.json; [ ! -f "$STAGE" ] || take_stage "$STAGE"
[ -z "${PICTURE:-}" ] || printf 'RES=%s\nQUALITY=%s\n' $PICTURE > "$B/../../../picture"   # e.g. "1920x1080 medium", this run only
"$MODS/tools/boxrun.sh" "$NAME" "{\"scenario\":\"$ID\",\"seconds\":${4:-170},\"maxSeconds\":${MAX:-900},\"shotEvery\":${5:-8},\"untilFinished\":$UNTIL,\"endingGrace\":200,\"fast\":true,\"speed\":${SPEED:-5}}"
O=$HOME/dow4-test/runs/$NAME; cp "$B/dumps/CustomMaps/custommaps.log" "$O/"
grep -E "phase Running|screen|result|speed:|phase Quitting" "$O/autoplay.log" || true
cp "$B/plugins/DoW4Campaign/film/log.txt" "$O/film.log" 2>/dev/null || true
[ ! -f "$STAGE" ] || { mkdir -p "$O/factions"; cp "$B"/plugins/DoW4Factions/debug/factions.log "$O/factions/" || true; }
grep -aE "stage:|cue " "$O/LogOutput.log" | cut -c1-240 || true
grep -a "was not added" "$O/LogOutput.log" | cut -c1-500 || true
grep -a "player_match_outcome" "$O/Player.log" | tail -1 | cut -c1-300 || true
