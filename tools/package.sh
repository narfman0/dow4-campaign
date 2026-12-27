#!/usr/bin/env bash
# A campaign as one zip to unpack into the game folder (the one with DawnOfWar4.exe; BepInEx must be there):
#   tools/package.sh [campaigns/lastdawn.json]   -> out/<campaign>.zip     (default: every campaign, out/campaigns.zip)
# It holds missions compiled from the game's own files: for the owner's machines only, never publish it.
# Missions with faction packs also get the DoW4 Factions plugin that knows mission slots, and the packs themselves.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; P=$T/BepInEx/plugins; mkdir -p "$P/DoW4CustomMaps/maps" "$P/DoW4Campaign/campaigns"
CS=("${@:-}"); [ -n "${CS[0]}" ] || CS=("$ROOT"/campaigns/*.json); NAME=campaigns; [ $# -ne 1 ] || NAME=$(basename "$1" .json)
FACTIONS=${DOW4_FACTIONS:-$ROOT/../dow4-factions-mission}
for c in "${CS[@]}"; do
  cp "$c" "$P/DoW4Campaign/campaigns/"
  for id in $(python3 -c "import json,sys;print(*[m['scenario'] for m in json.load(open(sys.argv[1]))['missions']])" "$c"); do
    python3 "$ROOT/tools/build_mission.py" "$(grep -l "\"id\": \"$id\"" "$ROOT"/missions/*.json)" --out "$P/DoW4CustomMaps/maps" | tail -1
  done
done
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$P/DoW4CustomMaps/"; cp "$ROOT/build/DoW4Campaign.dll" "$P/DoW4Campaign/"
F=("$P"/DoW4CustomMaps/maps/*/film.json); [ ! -f "${F[0]}" ] || python3 "$ROOT/tools/film_assets.py" "${F[@]}" "$P/DoW4Campaign/film"
S=("$P"/DoW4CustomMaps/maps/*/stage.json)
if [ -f "${S[0]}" ]; then
  mkdir -p "$P/DoW4Factions/packs"; cp "$FACTIONS"/build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$P/DoW4Factions/"
  for id in $(python3 -c "import json,sys;print(*{p for f in sys.argv[1:] for p in json.load(open(f))['packs'].values()})" "${S[@]}"); do
    repo=$(dirname "$(dirname "$(grep -lE "\"id\": *\"$id\"" "$ROOT"/../dow4-*/pack/pack.json | head -1)")")
    rsync -aL --exclude /models --exclude /cards --exclude /audio "$repo/pack/" "$P/DoW4Factions/packs/$id/"
    for k in models cards audio; do [ ! -d "$repo/out/$k" ] || rsync -aL "$repo/out/$k/" "$P/DoW4Factions/packs/$id/$k/"; done
  done
fi
grep -l '"TEST' -r "$P" --include=*.json && { echo "a test build got in" >&2; exit 1; }
mkdir -p "$ROOT/out"; rm -f "$ROOT/out/$NAME.zip"; (cd "$T" && zip -qr "$ROOT/out/$NAME.zip" BepInEx); ls -la "$ROOT/out/$NAME.zip"
