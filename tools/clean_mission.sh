#!/usr/bin/env bash
# A mission as it may be passed on, from a compiled one:  tools/clean_mission.sh <out/mission folder> <dest folder>
# Only our changes to the game's mission (tools/mission_patch.py), checked against the full one with the plugin's own code.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods-campaign}; S=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}
export DOTNET_ROOT=$S/dotnet9 PATH=$S/dotnet9:$PATH DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
T=$(mktemp -d -p "$S"); trap 'rm -rf "$T"' EXIT; ID=$(basename "$1"); mkdir "$T/patch" "$T/full"; ln -s "$(realpath "$1")" "$T/full/$ID"
python3 "$ROOT/tools/mission_patch.py" "$1" "$T/patch/$ID"
dotnet run --project "$MODS/tools/missioncheck" -c Release -- "$ROOT/../dow4-mods/dumps/build-27447005" "$T/patch" "$T/full"
mkdir -p "$2"; rsync -a --delete "$T/patch/$ID/" "$2/"
