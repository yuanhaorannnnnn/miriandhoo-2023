#!/bin/bash
# Construct a new editable art file. Rebuilds never replace a previous master.
# Run with a Python environment containing bpy==4.3.0 and NumPy.
set -euo pipefail
cd "$(dirname "$0")"/..
umask 077
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
mkdir -p .work
blend="${1:-.work/rebuild.blend}"
test ! -e "$blend" && test ! -L "$blend" || { echo "Destination exists. Choose a new filename." >&2; exit 2; }
BP="${BP:-python3}"
exec 9>.work/build.lock
flock -n 9
"$BP" -B -u - <<'PY'
from pathlib import Path
import bpy,hashlib
assert bpy.app.version[:3]==(4,3,0)
for tag,expected in [('shelf',(10496,2160)),('bright',(8960,1728))]:
    o=bpy.data.images.load(str(Path('assets',tag+'.exr').resolve()))
    assert tuple(o.size)==expected,(tag,tuple(o.size))
    print(tag,list(o.size))
    bpy.data.images.remove(o)
import sys
sys.path.insert(0,str(Path("source").resolve()))
from sea_state import bake
dest=Path('.work/sea')
if not (dest/'grid.npz').exists():bake(dest)
assert len(list(dest.glob('* m.npz')))==8
for item in Path('calibration/sea.sha256').read_text().splitlines():
    sha,filename=item.split('  ',1)
    with open(filename,'rb') as stream:
        if sha!=hashlib.file_digest(stream,'sha256').hexdigest():
            print('Different numerical environment or field',filename)
PY
"$BP" -B -u source/lab.py --passes "$(cat calibration/passes.txt)" --save "$blend"
sha256sum "$blend"
