#!/bin/bash
# Check the new build against the original only AFTER the isolated construction.
set -euo pipefail
umask 077
cd "$(dirname "$0")"/..
root=$(realpath -e "${1:?Pass the output of rebuild.sh}")
bp="${BP:?Set BP to the absolute path of the Python interpreter with bpy 4.3.0}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
orig="$PWD/成品/Miriandhoo.blend"
fresh="$root/Miriandhoo.blend"
test -s "$fresh" && test -s "$orig" && ! test "$fresh" -ef "$orig" || exit 2
dir="$root/checks"
mkdir "$dir"
plan=source/calibration/timeline.json
cmp "$plan" "$root/work/timeline.json"
"$bp" -B -u source/fingerprint.py "$orig" "$fresh" "$dir/fingerprint.json"
"$bp" -B -u source/check_release.py "$orig" "$fresh" "$dir/settings.json"
"$bp" -B -u source/inventory.py "$orig" "$plan" "$dir/reference"
"$bp" -B -u source/inventory.py "$fresh" "$plan" "$dir/rebuilt"
for name in projection native-keys;do cmp "$dir/reference/$name.json" "$dir/rebuilt/$name.json";done
"$bp" -B -u source/check_edit.py "$fresh" "$plan" "$dir/edit.json"
"$bp" -B -u source/check_light.py "$fresh" "$plan" "$dir/light.json"
"$bp" -B -u source/plate_bearings.py "$fresh" source/calibration/plate.json "$dir/supports.json"
"$bp" -B -u source/over_plate.py "$fresh" source/calibration/plate.json "$dir/grips.json"
"$bp" -B -u source/check_food.py "$fresh"
"$bp" -B -u source/underfoot.py "$fresh" "$dir/flowers.json"
"$bp" -B -u source/eye_path.py "$fresh" "$dir/eye.json"
python3 -B - "$dir" <<'PY'
import sys,json
from pathlib import Path
d=Path(sys.argv[1])
a,b=[json.loads((d/k/'inspection.json').read_text())for k in ['reference','rebuilt']]
h=json.loads((d/'fingerprint.json').read_text())
assert a.pop('master_sha256')==h['published']and b.pop('master_sha256')==h['rebuilt']
assert a==b and not any(r['differences']for r in h['items'].values())
print('SCENE VERIFIED')
PY
