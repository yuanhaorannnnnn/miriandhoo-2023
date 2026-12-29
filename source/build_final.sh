#!/bin/bash
# Build the shooting state and the calibrated revision from the new island.
set -euo pipefail
cd "$(dirname "$0")"/..
umask 077
export BP="${BP:-python3}" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
for n in .work/Initial.blend .work/Miriandhoo.blend .work/revision.json;do
  test ! -e "$n" && test ! -L "$n" || { echo "Use a new output directory";exit 1; }
done
test -s calibration/plate.json && test -s calibration/dawn.json
source/build.sh .work/Initial.blend
"$BP" -B -u source/on_plate.py .work/Initial.blend .work/plate.json --geometry .work/raw.npz
g++ -std=c++17 -O3 -shared -fPIC source/overhang.cpp -o .work/overhang.so
"$NUMPY_PY" -B -u - <<'PYTHON'
import sys, pathlib, shutil, json, hashlib
sys.path.insert(0,'source')
from satay_cut import sculpt
w=pathlib.Path('.work').resolve()
sculpt(w/'overhang.so',w/'raw.npz',w)
f=w/'platter.npz'
assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads(pathlib.Path('calibration/carving.json').read_text())['cache']
shutil.copyfile(f, 'calibration/platter.npz')
PYTHON
"$BP" -u source/revision.py .work/Initial.blend calibration/plate.json calibration/dawn.json .work/Miriandhoo.blend .work/revision.json
sha256sum .work/Initial.blend .work/Miriandhoo.blend
