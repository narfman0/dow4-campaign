#!/usr/bin/env bash
# A film as a video, picture from the running workshop (tools/boxlive.sh), sound from tools/film_sound.py:
#   tools/filmtake.sh <spec> <film> [fps]          -> build/takes/<film>.mkv, the picture alone
#   tools/filmtake.sh mux <spec> <film> <out.mp4>    with the newest sound and the words; needs no game
# Holds game data: for the owner's eyes, never publish it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); F=$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx/plugins/DoW4Campaign/film; TAKES=$ROOT/build/takes; mkdir -p "$TAKES"
if [ "$1" != mux ]; then
  SPEC=$1 FILM=$2 FPS=${3:-24}; [ -d "$F/cmd" ] || { echo "no workshop is running"; exit 1; }
  rm -rf "$F/frames"; N=$(wc -l < "$F/log.txt")
  printf 'hud off\nfilm ig_%s 0\nwait 120\nrec ig_%s %s\nmark\n' "$FILM" "$FILM" "$FPS" > "$F/cmd/r.tmp"; mv "$F/cmd/r.tmp" "$F/cmd/r$(date +%s).txt"
  for _ in $(seq 1 1800); do sleep 1; tail -n +$((N + 1)) "$F/log.txt" | grep -q " mark$" && break; done; sleep 3; tail -n +$((N + 1)) "$F/log.txt" | grep recorded
  ffmpeg -hide_banner -loglevel error -y -framerate "$FPS" -i "$F/frames/f%05d.png" -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p "$TAKES/$FILM.mkv"
  rm -rf "$F/frames"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$TAKES/$FILM.mkv"; exit
fi
SPEC=$2 FILM=$3 OUT=$4
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$SPEC"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$SPEC" "$FILM" > "$T/s.srt" <<'P'
import json, sys
t = n = 0; c = lambda s: "%02d:%02d:%02d,000" % (s // 3600, s // 60 % 60, s % 60)
for who, text, d in json.load(open(sys.argv[1]))["dialogs"][sys.argv[2]]["lines"]:
    if who: n += 1; print(f"{n}\n{c(t)} --> {c(t + d)}\n{text}\n")
    t += d
P
ffmpeg -hide_banner -loglevel error -y -i "$TAKES/$FILM.mkv" -i "$ROOT/build/sound/$ID/$FILM.ogg" -vf "subtitles=$T/s.srt:force_style='Fontsize=15,Outline=1,MarginV=16',format=yuv420p" -c:v libx264 -preset slow -crf 19 -c:a aac -b:a 256k -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 "$OUT"
