#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for w in "$@"; do
 f="ATF-01_C380-I2R_W$w.step"; h=$(sha256sum "$f"|cut -c1-64)
 inspect interference "$f" --margin 1.1 --attach-tol 0.001 >".Static$w.tmp" || test -s ".Static$w.tmp"
 test "$h" = "$(sha256sum "$f"|cut -c1-64)"
 python -c 'import sys,json;j=json.load(open(sys.argv[1]));print(j["solidCount"],{k:len(j[k]) for k in ("interferences","floatingSuspects","distanceFailures","contacts","clearancesUnderMarginMm")});print(str(j["interferences"])[:800]);assert not j["truncated"]' ".Static$w.tmp"
 mv ".Static$w.tmp" "Static$w.json"; echo "$h" > "Static$w.sha256"
done
