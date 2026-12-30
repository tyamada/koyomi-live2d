#!/bin/sh
set -eu
SRC=$(cd "$(dirname "$0")" && pwd)
D=$(cd "${D:-$SRC/../..}" && pwd)
export Z="$D/koyomi-base-motion-check-b30-h35-u4-color-r6" Y21="$D/koyomi-base-motion-check-b30-h35-u4-color-r21" Y17="$D/koyomi-base-motion-check-b30-h35-u4-color-r17"
work=$(mktemp -d "${TMPDIR:-/tmp}/koyomi-r22.XXXXXXXX")
echo "$work"
cp "$SRC"/*.py "$SRC"/*.sh "$work/"
cd "$work"
sh encode.sh
python3 verify.py
python3 summary.py
python3 comparison.py
python3 finger.py
python3 transition.py
