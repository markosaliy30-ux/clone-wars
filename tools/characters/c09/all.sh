cd /tmp/claude-0/s/950779553037/scratchpad
for l in ${1:-ultra high medium low};do v/bin/python build.py $l > b_$l.log 2>&1 & done;wait;grep -hE 'Error|TRIS|MB$' b_*.log;cp out/*.glb site/models/
