#!/usr/bin/env bash
# Film workshop: one long battle in the sandbox with a mission's sets and films:  tools/boxlive.sh <spec> <run name> [max seconds] ["WxH quality"]
# While it runs, tools/filmlook.sh swaps in the newest engine and film.json and takes pictures; "tools/filmlook.sh quit" ends it.
# No script of the mission runs (--test live): only the sets are there.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; MAIN=$ROOT/../dow4-mods; SPEC=$(realpath "$1"); NAME=$2; MAX=${3:-3600}
. "$ROOT/tools/box.sh"; take_box; trap leave_box EXIT
"$ROOT/tools/build.sh" > /dev/null
python3 "$ROOT/tools/build_mission.py" "$SPEC" --test live
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$SPEC")
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"
rsync -a --delete "$ROOT/out/$ID/" "$B/plugins/DoW4CustomMaps/maps/$ID/"
take_stage "$ROOT/out/$ID/stage.json"; F=$B/plugins/DoW4Campaign/film; mkdir -p "$F/cmd" "$F/shots"; rm -f "$F/log.txt" "$B"/autoplay/cmd/*
printf 'RES=%s\nQUALITY=%s\n' ${4:-1280x720 high} > "$B/../../../picture"
"$MODS/tools/boxrun.sh" "$NAME" "{\"scenario\":\"$ID\",\"seconds\":0,\"maxSeconds\":$MAX,\"shotEvery\":0,\"fast\":true}" || true
while pgrep -f '^[A-Z]:.*DoW4Test\.exe' > /dev/null; do sleep 2; done   # boxrun stops waiting after a while
mkdir -p "$HOME/dow4-test/runs/$NAME"; cp "$F/log.txt" "$HOME/dow4-test/runs/$NAME/film.log" || true
