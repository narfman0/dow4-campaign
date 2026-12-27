#!/usr/bin/env bash
# Build the campaign plugin and the film engine:  tools/build.sh [plugin|film]   -> build/DoW4Campaign.dll, build/film/DoW4Film.dll
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); S=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}; REF=${DOW4_REF:-$ROOT/../dow4-mods/ref}
export DOTNET_ROOT=$S/dotnet9 PATH=$S/dotnet9:$PATH DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
[ "${1:-plugin}" != plugin ] || dotnet build "$ROOT/plugin" -c Release -p:RefDir="$REF" -o "$ROOT/build" -v q -nologo
[ "${1:-film}" != film ] || dotnet build "$ROOT/film" -c Release -p:RefDir="$REF" -o "$ROOT/build/film" -v q -nologo
