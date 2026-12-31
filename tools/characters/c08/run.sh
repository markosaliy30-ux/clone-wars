cd "$(dirname "$0")"; export OMP_NUM_THREADS=1; rm -f done; nice v/bin/python tex.py 2>&1|grep -v WARN; bash go.sh "$1" "$2"; touch done
