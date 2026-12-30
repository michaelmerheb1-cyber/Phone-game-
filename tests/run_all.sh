#!/bin/bash
# Every check that needs no screen, about three minutes. Run it from anywhere: tests/run_all.sh
cd "$(dirname "$0")/.."; bad=0
say() { if [ "$2" = 0 ]; then echo "PASS  $1"; else echo "FAIL  $1"; bad=1; fi; }
timeout 600 godot4 --headless --path game --import > /tmp/hh_import.txt 2>&1
o=$(timeout 200 godot4 --headless --path game --import 2>&1 | grep -E "SCRIPT ERROR|SHADER ERROR|Parse Error"); [ -z "$o" ]; say "scripts and shaders load" $?; [ -n "$o" ] && echo "$o" | head
o=$(timeout 300 godot4 --headless --path game -s tests/straight.gd 2>&1); echo "$o" | grep -q "ALL STRAIGHT"; say "every gun shoots straight" $?; echo "$o" | grep "OFF"
o=$(timeout 300 godot4 --headless --path game -s tests/dance.gd 2>&1 | grep "lines:"); echo "$o" | grep -q "own line: 0\.[0-2] cm"; say "monsters keep to their lines" $?; echo "      $o"
o=$(python3 tools/build_web.py 2>&1); [ -s build/web/page/game.bin ] && ! echo "$o" | grep -q ERROR; say "web build" $?
s=$(stat -c %s build/web/page/game.bin 2>/dev/null || echo 0); [ "$s" -gt 1000000 ] && [ "$s" -lt 33500000 ]; say "game.bin fits: $s of 33500000 bytes" $?
o=$(timeout 120 node tests/web_boot.mjs 700 195,745 2>&1 | tail -1); echo "$o" | grep -q "^ran 700 frames"; say "web build starts and runs: $o" $?
python3 tools/check_data.py > /tmp/hh_data.txt; say "all effect keys referenced" $?; tail -n +2 /tmp/hh_data.txt
o=$(timeout 30 godot4 --headless --path game -s tests/regression.gd 2>&1); echo "$o" | grep -q "^PASS effects"; say "effects and recovery" $?; if [[ "$o" != *"PASS effects"* ]]; then echo "$o"; fi
save_dir=$(mktemp -d) || exit 1
o=$(XDG_DATA_HOME="$save_dir" timeout 30 godot4 --headless --path game -s tests/reopen.gd 2>&1)
echo "$o" | grep -q "^PASS reopen" && ! grep -q "ERROR:" <<<"$o"; say "interrupted saves and revive payout" $?
if [[ "$o" != *"PASS reopen"* || "$o" == *"ERROR:"* ]]; then echo "$o"; fi
o=$(timeout 45 godot4 --headless --path game -s tests/settle.gd 2>&1); echo "$o" | grep -q "^PASS keeper" && ! grep -q "ERROR:" <<<"$o"; say "keeper motion at 10 to 60 fps" $?; if [[ "$o" != *"PASS keeper"* ]]; then echo "$o"; fi
node tests/web_audio.mjs > /tmp/hh_audio.txt; say "audio playback and recovery" $?
timeout 20 godot4 --headless --path game -s tests/beat.gd > /tmp/hh_beat.txt 2>&1; say "native audio timing" $?; tail -2 /tmp/hh_beat.txt
exit $bad
