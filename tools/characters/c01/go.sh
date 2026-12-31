cd "$(dirname "$0")";export OMP_NUM_THREADS=1
[ "$2" = tex ] && nice v/bin/python tex.py 2>&1|grep -v WARN
v/bin/python mkbuild.py && nice v/bin/python build.py ${1:-ultra} > b.log 2>&1; grep -E 'loops|neckline|height|TRIS|MB$|Error|parting|necklace|line [0-9]' b.log;cp out/${1:-ultra}.glb site/models/
