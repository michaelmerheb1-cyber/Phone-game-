#!/bin/bash
# clips.sh models attach frames view clips...  one strip for each move
M=$1; A=$2; F=$3; V=$4; shift 4; cd $HOME/w/tmp; rm -f c__*
$HOME/w/forge/st.sh models=$M attach=$A clip=$(IFS=,; echo "$*") frames=$F size=${SZ:-300x330} fit=${FIT:-2.9} h=${H:-0.95} views=$V out=$HOME/w/tmp/c_ play=${PLAY:-hold} look=${LOOK_:-studio}
L=""; n=$(echo $V | tr ',' '\n' | wc -l); for c in "$@"; do for k in $(seq 0 $((n-1))); do L="$L $(ls c__${c}${k}_*.png)"; done; done; $HOME/w/v/bin/python $HOME/w/forge/tile.py ${OUT:-t5.png} $F $L
