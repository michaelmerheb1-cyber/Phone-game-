#!/bin/bash
# view.sh  hero beside its sheet
cd /root/w/tmp; /root/w/forge/st.sh size=640x700 out=/root/w/tmp/st; /root/w/v/bin/python /root/w/forge/cmp.py t1.png 02-bellkeeper.png 766 190 290,0 750,0 1207,0 st_0_000.png st_1_000.png st_2_000.png
cd ~/w/tmp; ~/w/forge/st.sh size=900x900 out=/root/w/tmp/z at=0,1.45,0 fit=1.0 views=0:5,180:10; ~/w/forge/st.sh size=900x900 out=/root/w/tmp/y at=0,0.85,0 fit=1.1 views=180:5,40:5; ~/w/v/bin/python ~/w/forge/tile.py t2.png 2 z_0_000.png z_1_000.png y_0_000.png y_1_000.png
