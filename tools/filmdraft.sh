#!/usr/bin/env bash
# Draft pictures of a film without the game (Blender, see filmdraft.py):  tools/filmdraft.sh <spec> <film> <columns> <second> [second ...]
# DRAFT=640x360x40 (width, height, samples). Pictures and a sheet in ~/dow4-test/film/draft/
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); S=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}; OUT=$HOME/dow4-test/film/draft; mkdir -p "$OUT"
# the blender.org build of the campaign-shots project: Fedora's package cannot load its own colour profile
BL=$(ls -d "$HOME"/.cache/campaign-shots/blender-*-linux-x64/blender | sort -V | tail -1)
SPEC=$1 FILM=$2 COLS=$3; shift 3
export DOTNET_ROOT=$S/dotnet9 PATH=$S/dotnet9:$PATH DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
[ "$ROOT/build/preview/Preview.dll" -nt "$ROOT/film/Shapes.cs" ] || dotnet build "$ROOT/film_preview" -c Release -o "$ROOT/build/preview" -v q -nologo > /dev/null
R=$(python3 "$ROOT/tools/build_mission.py" "$SPEC" --test live --out "$S/draft") || exit 1; J=${R##*-> }/film.json; X=$S/draft/shapes-$(basename "${R##*-> }")
dotnet "$ROOT/build/preview/Preview.dll" "$J" "$X" > /dev/null
M=$(cd "$ROOT/tools" && python3 -c "
import json,sys; from build_mission import model_file
print(','.join(f'{m}={model_file(m)}' for m in sorted({i['model'] for s in json.load(open(sys.argv[1]))['sets'].values() for i in s['items'] if 'model' in i})))" "$J")
# a few pictures at a time: each uses several cores
printf '%s\n' "$@" | xargs -P "${JOBS:-3}" -I{} env -i HOME="$HOME" PATH=/usr/bin:/bin DRAFT="${DRAFT:-640x360x40}" DEBUG="${DEBUG:-}" "$BL" -b -noaudio --factory-startup --python-exit-code 3 -P "$ROOT/tools/filmdraft.py" -- "$J" "$FILM" "$X" "$ROOT/film/assets/tex" "$M" "$OUT" {} > "$OUT/log.txt" 2>&1 || { grep -E "Error|error|line " "$OUT/log.txt" | tail -12; exit 1; }
cd "$OUT"; L=(); for t in "$@"; do L+=(-label "$t" "$FILM-$t.jpg"); done
magick montage "${L[@]}" -tile "${COLS}x" -geometry 640x360+3+3 -background '#222' -fill white "$FILM.jpg"; echo "$OUT/$FILM.jpg"
