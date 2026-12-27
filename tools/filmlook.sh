#!/usr/bin/env bash
# Pictures of a film's moments from the running workshop (tools/boxlive.sh):
#   tools/filmlook.sh <spec> <film> <columns> <second> [second ...]    -> ~/dow4-test/film/<film>.jpg (a sheet) and <film>-<second>.jpg
#   tools/filmlook.sh raw <<< "command lines"      see film/Entry.cs      |     tools/filmlook.sh quit
# Rebuilds the engine and the film first, so what you see is what the files say.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); B=$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx; F=$B/plugins/DoW4Campaign/film; OUT=$HOME/dow4-test/film; mkdir -p "$OUT"
[ "$1" != quit ] || { echo quit > "$B/autoplay/cmd/q.txt"; exit; }
[ -d "$F/cmd" ] || { echo "no workshop is running"; exit 1; }
N=$(wc -l < "$F/log.txt" 2>/dev/null || echo 0)
send() { cat > "$F/cmd/c.tmp"; mv "$F/cmd/c.tmp" "$F/cmd/c$(date +%s%N).txt"; for _ in $(seq 1 "$1"); do sleep 1; tail -n +$((N + 1)) "$F/log.txt" | grep -q " mark$" && break; done; tail -n +$((N + 1)) "$F/log.txt" | grep -vE " (mark|shot .*)$" | cut -c1-400; }
if [ "$1" = raw ]; then (cat; echo mark) | send 120
else
  SPEC=$1 FILM=$2 COLS=$3; shift 3
  "$ROOT/tools/build.sh" film 2>&1 | grep -E " error " | sed 's/\[.*//' | sort -u | head -20 && exit 1
  R=$(python3 "$ROOT/tools/build_mission.py" "$SPEC" --test live) || exit 1; D=${R##*-> }; ID=$(basename "$D")
  python3 "$ROOT/tools/film_assets.py" "$D/film.json" "$F" > /dev/null; cmp -s "$D/film.json" "$B/plugins/DoW4CustomMaps/maps/$ID/film.json" || { cp "$D/film.json" "$B/plugins/DoW4CustomMaps/maps/$ID/film.tmp"; mv "$B/plugins/DoW4CustomMaps/maps/$ID/film."{tmp,json}; sleep 2; }
  sleep 1; rm -f "$F"/shots/*
  (echo 'hud off'; [ -z "${SET:-}" ] || tr ';' '\n' <<< "$SET" | sed 's/^/set /'; for t in "$@"; do printf 'film ig_%s %s\nwait %s\nshot %s-%s\n' "$FILM" "$t" "${WAIT:-40}" "$FILM" "$t"; done; echo unset; echo mark) | send 400
fi
sleep 1; L=(); for f in "$F"/shots/*.png; do [ -e "$f" ] || continue; magick "$f" -quality 92 "$OUT/$(basename "${f%.png}").jpg" && rm -f "$f"; done
[ "${FILM:-}" = "" ] || { cd "$OUT"; for t in "$@"; do L+=(-label "$t" "$FILM-$t.jpg"); done; magick montage "${L[@]}" -tile "${COLS}x" -geometry 800x450+3+3 -background '#222' -fill white "$FILM.jpg"; echo "$OUT/$FILM.jpg"; }
