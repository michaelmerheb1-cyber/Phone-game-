#!/bin/bash
# Every check that needs no screen. Run from anywhere with bash tests/run_all.sh
cd "$(dirname "$0")/.." || exit 1
bad=0
say() { if [ "$2" = 0 ]; then echo "PASS  $1"; else echo "FAIL  $1"; bad=1; fi; }

# Godot may abort one function on an assertion, print PASS from its caller
# and exit zero. Check the full log as well as the exit status and result.
check_log() {
    local name="$1" log="$2" expected="$3"
    shift 3
    if "$@" >"$log" 2>&1 && ! grep -Eq 'ERROR:|Parse Error|^REJECTED' "$log" && grep -Eq "$expected" "$log"; then
        say "$name" 0
    else
        say "$name" 1
        cat "$log"
    fi
}
logs=$(mktemp -d) || exit 1
echo "Logs in $logs"
imports() {
    timeout 600 godot4 --headless --path game --import &&
        timeout 200 godot4 --headless --path game --import
}
check_log "scripts and shaders load" "$logs/import" 'Godot Engine' imports
check_log "every gun shoots straight" "$logs/gun" '^ALL STRAIGHT' env XDG_DATA_HOME="$logs/data" timeout 300 godot4 --headless --path game -s tests/straight.gd
check_log "monsters keep to their lines" "$logs/dance" '^lines: [1-9][0-9]* monsters, .*own line: 0\.[0-2] cm' env XDG_DATA_HOME="$logs/data" timeout 300 godot4 --headless --path game -s tests/dance.gd
grep '^lines:' "$logs/dance"
check_log "web build" "$logs/build" '^exported' python3 tools/build_web.py
s=$(stat -c %s build/web/page/game.bin 2>/dev/null || echo 0)
[ "$s" -gt 1000000 ] && [ "$s" -lt 33500000 ]; say "game.bin fits: $s of 33500000 bytes" $?
check_log "web build starts and runs" "$logs/web" '^ran 700 frames, [1-9][0-9]* draws, [1-9][0-9]* sounds' timeout 120 node tests/web_boot.mjs 700 195,745
tail -1 "$logs/web"
python3 tools/check_data.py > "$logs/data.txt"; say "all effect keys referenced" $?; tail -n +2 "$logs/data.txt"
check_log "effects and recovery" "$logs/rules" '^PASS effects' timeout 30 godot4 --headless --path game -s tests/regression.gd
check_log "interrupted saves and revive payout" "$logs/reopen" '^PASS reopen' env XDG_DATA_HOME="$logs/recovery" timeout 30 godot4 --headless --path game -s tests/reopen.gd
check_log "keeper motion at 10 to 60 fps" "$logs/keeper" '^PASS keeper' timeout 45 godot4 --headless --path game -s tests/settle.gd
node tests/web_instances.mjs > "$logs/instances"; say "web instance stream selection" $?
node tests/web_audio.mjs --exported > "$logs/audio"; say "audio playback and recovery" $?
check_log "native audio timing" "$logs/beat" '^PASS .*music clock samples' timeout 20 godot4 --headless --path game -s tests/beat.gd
tail -2 "$logs/beat"
exit $bad
