cd "$(dirname "$0")"; export OMP_NUM_THREADS=2
nice v/bin/python bake.py 2>&1|grep -v WARN;nice v/bin/python tex.py 2>&1|grep -v WARN;bash all.sh ultra|tail -2;bash sheet.sh ${1:-3:face:22,3:face:4,3:bust:150,3:face:-25}
