#!/usr/bin/env bash
# The campaign as one zip to unpack into the game folder (the one with DawnOfWar4.exe; BepInEx must be there):
#   tools/package.sh   -> out/ashes-campaign.zip
# It holds missions compiled from the game's own files: for the owner's machines only, never publish it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; P=$T/BepInEx/plugins; mkdir -p "$P/DoW4CustomMaps/maps" "$P/DoW4Campaign/campaigns"
for m in "$ROOT"/missions/*.json; do python3 "$ROOT/tools/build_mission.py" "$m" --out "$P/DoW4CustomMaps/maps"; done
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$P/DoW4CustomMaps/"; cp "$ROOT/build/DoW4Campaign.dll" "$P/DoW4Campaign/"
cp "$ROOT"/campaigns/*.json "$P/DoW4Campaign/campaigns/"
mkdir -p "$ROOT/out"; rm -f "$ROOT/out/ashes-campaign.zip"; (cd "$T" && zip -qr "$ROOT/out/ashes-campaign.zip" BepInEx)
grep -l '"TEST' -r "$P" && { echo "a test build got in" >&2; exit 1; }
unzip -l "$ROOT/out/ashes-campaign.zip" | tail -25
