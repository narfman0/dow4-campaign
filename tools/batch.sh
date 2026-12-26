#!/usr/bin/env bash
# Several runs in one hold of the sandbox:  tools/batch.sh "SPEED=1 boxtest.sh missions/m02.json s2 scenes 90 2" "boxcampaign.sh ..."
# Output of each run in ~/dow4-test/runs/<name>.log
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1; ROOT=$PWD; MAIN=$ROOT/../dow4-mods
. tools/box.sh; take_box; trap 'BOX_HELD=; leave_box' EXIT; export BOX_HELD=1
for c in "$@"; do
  env=(); read -ra w <<< "$c"; while [[ ${w[0]} == *=* ]]; do env+=("${w[0]}"); w=("${w[@]:1}"); done
  env "${env[@]}" "tools/${w[0]}" "${w[@]:1}" > "$HOME/dow4-test/runs/${w[2]}.log" 2>&1; echo "${w[2]}: exit $?"
done
