cd /root/w/forge; h(){ SZ=1206x2609 CROP=100,760,1106,1500 K=0.9 COL=1 timeout 85 ./dh.sh c3_$1 hall=$2 no=$1 kinds=$3 moves=0 beats=0.3 first=-7 "${@:4}" >/dev/null 2>&1; }
h 1 crypt smith,crankman,plater,cinderling "$@" & h 3 orangery briar,sprout,plater "$@" & wait; h 4 vault lancer,rime,smith "$@" & h 5 treasury mimic,penny,crankman "$@" & wait
/root/w/v/bin/python -c "
from PIL import Image
W=Image.new('RGB',(1830,1346))
for i,k in enumerate((1,3,4,5)): W.paste(Image.open(f'/root/w/tmp/dh_c3_{k}.png').convert('RGB'),((i%2)*915,i//2*673))
W.save('/root/w/tmp/c3_halls.png')"
