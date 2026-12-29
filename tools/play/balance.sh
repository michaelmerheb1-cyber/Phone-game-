#!/bin/bash
# Fights by the computer player, three blocks of runs side by side: tools/play/balance.sh SKILL HALLS RUNS_PER_BLOCK
#   tools/play/balance.sh 0.5 1 20    an average player in hall 1     tools/play/balance.sh 1 6 8    a good player through all six
# "end H1" means he died in hall 1. "end H2" after halls=1, or "end H7" after halls=6, means he got through.
cd "$(dirname "$0")/../.."; d=$(mktemp -d)
for f in 0 100 200; do timeout 900 godot4 --headless --path game -s tests/balance.gd -- skill=$1 halls=$2 runs=$3 from=$f show=99 > $d/$f.txt 2>&1 & done; wait
echo "skill $1, halls $2: $(cat $d/*.txt | grep -o 'end H.' | sort | uniq -c | tr '\n' ' ')"; echo "died in hall 1 at second: $(cat $d/*.txt | grep 'end H1' | grep -o ' t=[0-9]*' | sort | tr '\n' ' ')"; rm -rf "$d"
