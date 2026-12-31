cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
v/bin/python mkbuild.py $(basename $PWD)||exit 1
for p in "ultra medium" "high low";do (for l in $p;do nice v/bin/python build.py $l >b_$l.log 2>&1;done)& done;wait
for l in ultra high medium low;do echo $l $(grep -hE 'Error|TRIS|MB$|stalled' b_$l.log);done;cp out/*.glb site/models/

nice timeout 110 node shot.js 3:face:20,2:face:20,1:face:20,0:face:20 2>&1|grep -v 404; v/bin/python ../../sheet.py 4;cp cmp.png levels.png
nice timeout 110 node shot.js 3:face:60,1:face:60,1:face:-60,0:face:-60 2>&1|grep -v 404;v/bin/python ../../sheet.py 4