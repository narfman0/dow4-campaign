#!/usr/bin/env bash
# Run a whole campaign in the windowless sandbox:  tools/boxcampaign.sh <campaigns/x.json> <run name> [win|none] [seconds] [shot interval]
# Every mission is built with --test win, so it ends by itself; AutoPlay starts the campaign and presses Continue.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; MAIN=$ROOT/../dow4-mods; C=$(realpath "$1"); NAME=$2; END=${3:-win}
B=${DOW4_BOX:-$HOME/dow4-test/box1}/game/DawnOfWar4/BepInEx; ARGS=(); [ "$END" = none ] || ARGS=(--test "$END")
busy() { pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null; }
while busy; do sleep 5; done
# the sandbox is shared: leave it with the main checkout's plugins and none of our missions
clean() { rm -rf "$B/plugins/DoW4Campaign" "$B"/plugins/DoW4CustomMaps/maps/*_Ashes_m*; cp "$MAIN/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"; cp "$MAIN/build/AutoPlay/DoW4AutoPlay.dll" "$B/plugins/DoW4AutoPlay/"; }
trap clean EXIT
P=$B/plugins/DoW4Campaign; mkdir -p "$P/campaigns"
for id in $(python3 -c "import json,sys;print(*[m['scenario'] for m in json.load(open(sys.argv[1]))['missions']])" "$C"); do
  python3 "$ROOT/tools/build_mission.py" "$(grep -l "\"id\": \"$id\"" "$ROOT"/missions/*.json)" "${ARGS[@]}"
  rsync -a --delete "$ROOT/out/$id/" "$B/plugins/DoW4CustomMaps/maps/$id/"
done
cp "$ROOT/build/DoW4Campaign.dll" "$P/"; cp "$C" "$P/campaigns/"; cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
"$MODS/tools/boxrun.sh" "$NAME" "{\"campaign\":\"$ID\",\"seconds\":${4:-420},\"maxSeconds\":1200,\"shotEvery\":${5:-10}}"
O=$HOME/dow4-test/runs/$NAME; cp "$B/dumps/CustomMaps/custommaps.log" "$O/"
grep -v "^$" "$O/autoplay.log"; grep -a "DoW4 Campaign" "$O/LogOutput.log" || true
grep -a "player_match_outcome" "$O/Player.log" | cut -c1-260 || true
