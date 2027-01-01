#!/bin/sh
set -eu
# Run only after the offline stages exit. No concurrent validation jobs.
for i in 1 2 3; do
  node latency39.cjs "$i"
done
python3 timing39.py
