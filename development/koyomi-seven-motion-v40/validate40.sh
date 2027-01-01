#!/bin/sh
# Run in the calculation directory after overlaying the v40 files on v39.
set -eu
mkdir .v40-validation
trap 'rmdir .v40-validation' EXIT
P=${PYTHON:-python3}
mkdir -p final checked
seq 0 3 | xargs -P4 -n1 "$P" background40.py node stress39.cjs final >all40
seq 0 3 | xargs -P4 -n1 "$P" background40.py node continuity39.cjs >cont40
"$P" background40.py "$P" regression40.py
seq 0 175 | xargs -P6 -n3 "$P" background40.py "$P" verify39.py
"$P" background40.py "$P" regression40.py mesh
