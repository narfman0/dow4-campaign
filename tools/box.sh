# Shared by boxtest.sh and boxcampaign.sh: one run at a time in the sandbox that every session on this machine uses.
B=${DOW4_BOX:-$HOME/dow4-test/box1}/game/DawnOfWar4/BepInEx
running() { pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null; }
# dow4-factions' boxmatch.sh waits while any command line holds "tools/boxrun.sh", looking every 10 s, and then takes a
# few seconds to install its packs. So: hold such a command line, wait that long, and give way if a run started meanwhile.
take_box() {
  [ -z "${BOX_HELD:-}" ] || return 0   # tools/batch.sh holds it for several runs
  while :; do
    while running; do sleep 5; done
    bash -c 'exec -a "campaign holds the sandbox: tools/boxrun.sh" sleep 3600' & HOLD=$!
    sleep 25
    running || break
    kill $HOLD; wait $HOLD 2>/dev/null || true
  done
}
# leave the sandbox with the main checkout's plugins and none of our missions
leave_box() {
  rm -rf "$B/plugins/DoW4Campaign" "$B"/plugins/DoW4CustomMaps/maps/*_Ashes_m*
  cp "$MAIN/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"; cp "$MAIN/build/AutoPlay/DoW4AutoPlay.dll" "$B/plugins/DoW4AutoPlay/"
  [ -n "${BOX_HELD:-}" ] || kill $HOLD 2>/dev/null || true
}
