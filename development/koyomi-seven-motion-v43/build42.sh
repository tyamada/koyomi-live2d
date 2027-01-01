#!/bin/sh
set -eu
clang++ -std=c++17 -O3 -dynamiclib sweep42.cpp -o sweep42.dylib
clang -O2 -bundle -undefined dynamic_lookup -I"$(dirname "$(command -v node)")/../include/node" cadence42.c -o cadence42.node

clang++ -std=c++17 -O3 -dynamiclib draw.cpp -o draw.dylib
node init43.cjs
