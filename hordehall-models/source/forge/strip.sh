#!/bin/bash
# strip.sh model clip frames [view] [args]: frames of one move in rows -> tmp/strip_<model>_<clip>.png
M=$1; C=$2; F=$3; V=${4:-25:12}; shift 4; O=/root/w/tmp/sq_${M}_$C; rm -f ${O}_*; /root/w/forge/cs.sh $M clip=$C frames=$F views=$V out=$O size=${SZ:-300x330} "$@"
/root/w/v/bin/python /root/w/forge/tile.py /root/w/tmp/strip_${M}_$C.png ${COL:-8} $(ls ${O}_*.png | sort)
