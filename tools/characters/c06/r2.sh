cd "$(dirname "$0")";export OMP_NUM_THREADS=1
nice v/bin/python bake.py > bake.log 2>&1 || tail -5 bake.log; nice v/bin/python tex.py > tex.log 2>&1 || tail -5 tex.log
bash go.sh ultra
