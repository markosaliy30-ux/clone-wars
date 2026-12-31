cd "$(dirname "$0")"
for l in ${1:-ultra high medium low};do OMP_NUM_THREADS=1 nice v/bin/python build.py $l > b_$l.log 2>&1 & done;wait;grep -hE 'Error|TRIS|MB$' b_*.log;cp out/*.glb site/models/
