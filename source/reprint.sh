#!/bin/bash
# Only the six selected stills, with the original camera and shooting stage.
set -euo pipefail
umask 077
cd "$(dirname "$0")"/..
root=$(realpath -e "${1:?Pass the output of rebuild.sh}")
test -s "$root/work/Initial.blend"
test -s "$root/Miriandhoo.blend"
BP="${BP:?Set BP to the absolute path of the Python interpreter with bpy 4.3.0}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
mkdir "$root/prints"
"$BP" -B -u source/render.py "$root/work/Initial.blend" "$root/prints" still 149 71 74 265 207 --size 3840 --samples 168 --threshold .0105
"$BP" -B -u source/render.py "$root/Miriandhoo.blend" "$root/prints" still 229 --size 3840 --samples 168 --threshold .0105
