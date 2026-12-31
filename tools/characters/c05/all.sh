cd "$(dirname "$0")"
for l in ${1:-ultra high medium low};do v/bin/python build.py $l > b_$l.log 2>&1 & done;wait;grep -hE 'Error|TRIS|MB$' b_*.log;mkdir -p site/models/c05;cp out/*.glb site/models/c05/
