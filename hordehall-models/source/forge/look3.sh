#!/bin/bash
# look3.sh model : rest walk pose from four sides, large
M=$1; O=/root/w/tmp/lk_$M; cd /root/w/forge; ./cs.sh $M clip=${2:-walk} frames=${3:-1} views=${V:-15:12,335:38,90:15,190:20} out=$O size=470x560 fit=${FIT:-3.3} h=${HH:-1.35} </dev/null
/root/w/v/bin/python tile.py /root/w/tmp/look3_$M.png 4 $(ls ${O}_*.png | sort | head -4)
