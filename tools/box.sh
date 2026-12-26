# Shared by boxtest.sh, boxcampaign.sh and batch.sh: one run at a time in the sandbox that every session on this machine uses.
B=${DOW4_BOX:-$HOME/dow4-test/box1}/game/DawnOfWar4/BepInEx
# Get in line with the rule all sessions share (dow4-factions tools/box_wait.sh), then put up our own reservation, which
# that rule respects once it is 12 s old and which lasts for a whole batch.
take_box() {
  [ -z "${BOX_HELD:-}" ] || return 0   # tools/batch.sh holds it for several runs
  . "$ROOT/../dow4-factions/tools/box_wait.sh"; box_wait 14400 || exit 3
  bash -c 'exec -a "campaign holds the sandbox: tools/boxrun.sh" sleep 5400' & HOLD=$!
  sleep 15; kill "$BOX_MARK" 2>/dev/null || true
}
# leave the sandbox with the main checkout's plugins and none of our missions
leave_box() {
  rm -rf "$B/plugins/DoW4Campaign" "$B"/plugins/DoW4CustomMaps/maps/*_Ashes_m*
  cp "$MAIN/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"; cp "$MAIN/build/AutoPlay/DoW4AutoPlay.dll" "$B/plugins/DoW4AutoPlay/"
  [ -n "${BOX_HELD:-}" ] || kill $HOLD 2>/dev/null || true
}
