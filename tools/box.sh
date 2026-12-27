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
# A mission with a stage.json (faction packs, cues): our campaign plugin, the factions plugin and the packs it names. What
# another session left in plugins/DoW4Factions is set aside and put back by leave_box.
FACTIONS=${DOW4_FACTIONS:-$ROOT/../dow4-factions-mission}; [ -d "$FACTIONS" ] || FACTIONS=$ROOT/../dow4-factions
ASIDE=$(dirname "$(dirname "$B")")/../aside-campaign
take_stage() {  # <stage.json>
  local P=$B/plugins/DoW4Factions C=$B/config/narfman0.dow4.factions.cfg id repo k
  mkdir -p "$B/plugins/DoW4Campaign"; cp "$ROOT/build/DoW4Campaign.dll" "$B/plugins/DoW4Campaign/"
  [ ! -f "$(dirname "$1")/film.json" ] || python3 "$ROOT/tools/film_assets.py" "$(dirname "$1")/film.json" "$B/plugins/DoW4Campaign/film"
  if [ ! -d "$ASIDE" ]; then mkdir -p "$ASIDE"; [ ! -d "$P" ] || mv "$P" "$ASIDE/"; [ ! -f "$C" ] || mv "$C" "$ASIDE/"; fi
  mkdir -p "$P/packs"; cp "$FACTIONS"/build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$P/"
  printf '[General]\nEnabled = true\n[Test]\nCensus = true\n' > "$C"
  for id in $(python3 -c "import json,sys;print(*set(json.load(open(sys.argv[1]))['packs'].values()))" "$1"); do
    repo=$(dirname "$(dirname "$(grep -lE "\"id\": *\"$id\"" "$ROOT"/../dow4-*/pack/pack.json | head -1)")")
    [ -f "$repo/pack/pack.json" ] || { echo "no pack repo for '$id'"; return 1; }
    rsync -aL --delete --exclude /models --exclude /cards --exclude /audio "$repo/pack/" "$P/packs/$id/"
    [ -z "${CLEAN:-}" ] || { rm -rf "$P/packs/$id"/{models,cards,audio}; echo "pack $id from $repo, tables only"; continue; }  # as tools/release.sh ships it
    for k in models cards audio; do [ ! -d "$repo/out/$k" ] || rsync -aL --delete "$repo/out/$k/" "$P/packs/$id/$k/"; done
    echo "pack $id from $repo"
  done
}
# leave the sandbox with the main checkout's plugins and none of our missions
leave_box() {
  rm -rf "$B/plugins/DoW4Campaign" "$B"/plugins/DoW4CustomMaps/maps/*_{Ashes_m,LastDawn_}*
  if [ -d "$ASIDE" ]; then
    rm -rf "$B/plugins/DoW4Factions" "$B/config/narfman0.dow4.factions.cfg"
    [ ! -d "$ASIDE/DoW4Factions" ] || mv "$ASIDE/DoW4Factions" "$B/plugins/"
    [ ! -f "$ASIDE/narfman0.dow4.factions.cfg" ] || mv "$ASIDE/narfman0.dow4.factions.cfg" "$B/config/"
    rmdir "$ASIDE"
  fi
  cp "$MAIN/build/CustomMaps/DoW4CustomMaps.dll" "$B/plugins/DoW4CustomMaps/"; cp "$MAIN/build/AutoPlay/DoW4AutoPlay.dll" "$B/plugins/DoW4AutoPlay/"
  [ -n "${BOX_HELD:-}" ] || kill $HOLD 2>/dev/null || true
}
