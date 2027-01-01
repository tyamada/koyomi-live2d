#!/bin/sh
set -eu
clang -O2 -bundle -undefined dynamic_lookup -I"$(dirname "$(command -v node)")/../include/node" cadence42.c -o cadence42.node
