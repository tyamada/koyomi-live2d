#!/bin/sh
set -eu
mkdir .v39-validation || exit 1
trap 'rmdir .v39-validation' EXIT
mkdir -p checked
seq 0 3 | xargs -P4 -n1 node stress39.cjs final >all39
seq 0 3 | xargs -P4 -n1 node continuity39.cjs >cont2
node stalls39.cjs >stalls39.csv
seq 0 175 | xargs -P6 -n3 python3 verify39.py
python3 report39.py
sh measure39.sh
