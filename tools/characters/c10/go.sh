cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
v/bin/python mkbuild.py $(basename $PWD) || exit 1
nice v/bin/python build.py $1 > b_$1.log 2>&1; grep -vE 'INFO|Warn|WARN|ERR|m=bpy|^\s*$|lash$|lash 180|eye' b_$1.log|tail -${3:-16};cp out/$1.glb site/models/
nice timeout 110 node shot.js $2;v/bin/python ../../sheet.py $(echo $2|tr ',' '\n'|wc -l)
