#!/usr/bin/env bash
# Run a whole campaign in the windowless sandbox:  tools/boxcampaign.sh <campaigns/x.json> <run name> [win|play|none] [seconds] [shot interval]
# Every mission is built with --test win, so it ends by itself; AutoPlay starts the campaign and presses Continue.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; MAIN=$ROOT/../dow4-mods; C=$(realpath "$1"); NAME=$2; END=${3:-win}
ARGS=(); [ "$END" = none ] || ARGS=(--test "$END")
. "$ROOT/tools/box.sh"; take_box; trap leave_box EXIT
P=$B/plugins/DoW4Campaign; mkdir -p "$P/campaigns"
for id in $(python3 -c "import json,sys;print(*[m['scenario'] for m in json.load(open(sys.argv[1]))['missions']])" "$C"); do
  python3 "$ROOT/tools/build_mission.py" "$(grep -l "\"id\": \"$id\"" "$ROOT"/missions/*.json)" "${ARGS[@]}"
  if [ -n "${CLEAN:-}" ]; then "$ROOT/tools/clean_mission.sh" "$ROOT/out/$id" "$B/plugins/DoW4CustomMaps/maps/$id"  # as tools/release.sh ships it
  else rsync -a --delete "$ROOT/out/$id/" "$B/plugins/DoW4CustomMaps/maps/$id/"; fi
  [ ! -f "$ROOT/out/$id/stage.json" ] || take_stage "$ROOT/out/$id/stage.json"
done
cp "$ROOT/build/DoW4Campaign.dll" "$P/"; cp "$C" "$P/campaigns/"; cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"
if [ -n "${ZIP:-}" ]; then  # ZIP=dist/x.zip: what a release holds, nothing of our own builds. END=none also takes its missions; else ours stay, which end by themselves
  Z=$(mktemp -d -p "$HOME/.hermes/cache/scratch"); unzip -q "$ZIP" -d "$Z"; rm -rf "$P" "$B/plugins/DoW4Factions"
  if [ "$END" = none ]; then rm -rf "$B"/plugins/DoW4CustomMaps/maps/*_LastDawn_*; else rm -rf "$Z/BepInEx/plugins/DoW4CustomMaps/maps"; fi
  rsync -a "$Z/BepInEx/plugins/" "$B/plugins/"; rm -rf "$Z"; echo "installed $(basename "$ZIP")"
fi
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
"$MODS/tools/boxrun.sh" "$NAME" "{\"campaign\":\"$ID\",\"seconds\":${4:-420},\"maxSeconds\":${MAX:-1200},\"shotEvery\":${5:-10},\"fast\":true,\"speed\":${SPEED:-5}}"
O=$HOME/dow4-test/runs/$NAME; cp "$B/dumps/CustomMaps/custommaps.log" "$O/"
cp "$B/plugins/DoW4Campaign/film/log.txt" "$O/film.log" 2>/dev/null || true
grep -v "^$" "$O/autoplay.log"; grep -a "DoW4 Campaign" "$O/LogOutput.log" || true
grep -a "player_match_outcome" "$O/Player.log" | cut -c1-260 || true
