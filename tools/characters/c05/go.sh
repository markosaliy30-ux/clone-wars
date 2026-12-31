cd "$(dirname "$0")";export OMP_NUM_THREADS=1
nice bash all.sh "$1";grep -hA8 Traceback b_$1.log && exit 1
grep '^  \|height\|hoodie' b_$1.log|tr '\n' ' '
nice timeout 100 node shot.js $2; v/bin/python sheet.py 4
