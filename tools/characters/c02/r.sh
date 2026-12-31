cd "$(dirname "$0")";export OMP_NUM_THREADS=1
nice bash all.sh "$1";nice timeout 280 node shot.js $2 && v/bin/python sheet.py 4
