#!/usr/bin/env bash
# What the sandbox's game really plays, without a sound in the room:  tools/hear.sh <out.wav> <command ...>
# Puts the game (DoW4Test.exe only) on a silent output of its own while the command runs, and records that output.
set -uo pipefail
OUT=$(realpath -m "$1"); shift; S=film_ears_$$
M=$(pactl load-module module-null-sink sink_name=$S rate=48000 channels=2) || exit 1
parec -d $S.monitor --format=s16le --rate=48000 --channels=2 --file-format=wav "$OUT" & P=$!
( while sleep .5; do N=$(pactl list short sinks | awk -v s=$S '$2==s{print $1}')
    pactl list sink-inputs | awk '/^Sink Input/{i=substr($3,2)} /^\tSink:/{k=$2} /application.name = "DoW4Test.exe"/{print i,k}' | while read -r i k; do [ "$k" = "$N" ] || pactl move-sink-input "$i" $S; done
  done ) & W=$!
trap 'kill $W $P 2>/dev/null; wait $P 2>/dev/null; pactl unload-module $M' EXIT
"$@"
