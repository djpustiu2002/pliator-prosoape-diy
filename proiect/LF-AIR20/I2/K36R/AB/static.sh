#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p .control
inspect refs '@cad[AB.step]' --facts --planes --positioning > .control/facts.json
inspect interference AB.step --margin 1.0 --attach-tol 0.001 > .control/fit.json
python -B - <<'PY'
import json
j=json.load(open('.control/fit.json'));print({k:v for k,v in j.items() if k not in ['bodies','contacts','clearancesUnderMarginMm']});print('contacte',len(j['contacts']))
assert j['ok'] and not any(j[k] for k in ('truncated','interferences','floatingSuspects','distanceFailures'))
PY
