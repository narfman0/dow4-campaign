#!/usr/bin/env bash
# A campaign as a zip that may be passed on:  tools/release.sh campaigns/lastdawn.json <version>   -> dist/<Name>-<version>.zip
# Holds only what we made. Missions are changes to the game's own missions, applied on the player's machine (tools/clean_mission.sh);
# the sound is our voices and effects (tools/film_sound.py --own), the game's music plays on; the figures in the films and the faction
# packs' units are the game's (film/Stand.cs; pack tables without models). tools/package.sh makes the full zip for the owner's machines.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; FACTIONS=${DOW4_FACTIONS:-$ROOT/../dow4-factions}
C=$(realpath "$1"); V=$2; S=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}; export CLEAN=1
T=$(mktemp -d -p "$S"); trap 'rm -rf "$T"' EXIT; P=$T/zip/BepInEx/plugins; mkdir -p "$P/DoW4CustomMaps/maps" "$P/DoW4Campaign/campaigns" "$P/DoW4Factions/packs" "$ROOT/dist"
cp "$C" "$P/DoW4Campaign/campaigns/"; F=()
for id in $(python3 -c "import json,sys;print(*[m['scenario'] for m in json.load(open(sys.argv[1]))['missions']])" "$C"); do
  python3 "$ROOT/tools/build_mission.py" "$(grep -l "\"id\": \"$id\"" "$ROOT"/missions/*.json)" --out "$T/full" | tail -1
  "$ROOT/tools/clean_mission.sh" "$T/full/$id" "$P/DoW4CustomMaps/maps/$id"; F+=("$P/DoW4CustomMaps/maps/$id/film.json")
done
cp "$MODS/build/CustomMaps/DoW4CustomMaps.dll" "$P/DoW4CustomMaps/"; cp "$ROOT/build/DoW4Campaign.dll" "$P/DoW4Campaign/"
python3 "$ROOT/tools/film_assets.py" "${F[@]}" "$P/DoW4Campaign/film" | tee "$T/assets.txt"
! grep -qE "OUT OF STEP|no sound for" "$T/assets.txt" || { echo "mix the sound first: tools/film_sound.py --own" >&2; exit 1; }
cp "$FACTIONS"/build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$P/DoW4Factions/"; cp "$FACTIONS/LICENSE" "$FACTIONS/CREDITS.md" "$P/DoW4Factions/"
for id in $(python3 -c "import json,sys;print(*sorted({p for f in sys.argv[1:] for p in json.load(open(f))['packs'].values()}))" "$P"/DoW4CustomMaps/maps/*/stage.json); do
  repo=$(dirname "$(dirname "$(grep -lE "\"id\": *\"$id\"" "$ROOT"/../dow4-*/pack/pack.json | head -1)")"); mkdir -p "$P/DoW4Factions/packs/$id"
  git -C "$repo" ls-files 'pack/*.json' ':!pack/sources.json' ':!pack/art' | while read -r f; do cp "$repo/$f" "$P/DoW4Factions/packs/$id/"; done
  cp "$repo/README.md" "$P/DoW4Factions/packs/$id/"
done
cp "$ROOT/docs/licenses/NVorbis-LICENSE.txt" "$P/DoW4Campaign/film/"; cp "$ROOT/docs/licenses/NVorbis-LICENSE.txt" "$P/DoW4Factions/"
cp "$ROOT/LICENSE" "$P/DoW4Campaign/"; sed "s/@VERSION@/$V/" "$ROOT/docs/release-readme.md" > "$P/DoW4Campaign/README.md"
# nothing else may leave: every file must be of a kind and in a place we know to be ours
BAD=$(cd "$P" && find . -type f | grep -vE '^\./(DoW4CustomMaps/(DoW4CustomMaps\.dll|maps/[^/]+/((patch|meta|stage|film)\.json|config/.*\.json))|DoW4Campaign/(DoW4Campaign\.dll|LICENSE|README\.md|campaigns/[a-z]+\.json|film/((DoW4Film|NVorbis)\.dll|NVorbis-LICENSE\.txt)|film/assets/(standins\.json|tex/[a-z0-9_]+\.(png|raw))|film/sound/[^/]+/([a-z0-9_]+\.ogg|index\.json))|DoW4Factions/((DoW4Factions|NVorbis)\.dll|NVorbis-LICENSE\.txt|LICENSE|CREDITS\.md|packs/[a-z]+/[a-z_]+\.json|packs/[a-z]+/README\.md))$' || true)
[ -z "$BAD" ] || { printf 'these may not be in a release:\n%s\n' "$BAD" >&2; exit 1; }
for i in "$P"/DoW4Campaign/film/sound/*/index.json; do grep -q '"keepMusic": true' "$i" || { echo "$i is not our own sound" >&2; exit 1; }; done
for t in "$P"/DoW4Campaign/film/assets/tex/*; do git -C "$ROOT" ls-files --error-unmatch "film/assets/tex/$(basename "$t")" > /dev/null; done
! grep -rl '"TEST' "$P" --include=*.json || { echo "a test build got in" >&2; exit 1; }
Z=$ROOT/dist/$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['texts'][''].replace(' ',''))" "$C")-$V.zip; rm -f "$Z"; (cd "$T/zip" && zip -qr -9 "$Z" BepInEx); ls -la "$Z"; sha256sum "$Z"
