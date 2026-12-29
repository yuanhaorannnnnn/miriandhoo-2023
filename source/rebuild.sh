#!/bin/bash
# Isolated, offline construction from source, parameters and textures only.
set -euo pipefail
cd "$(dirname "$0")"/..
umask 077
BP="${BP:?Set BP to the absolute path of the Python interpreter with bpy 4.3.0}"
base="$("$BP" -B -c 'import sys;print(sys.base_prefix)')"
site="$(cd "$(dirname "$BP")"/.. && pwd -P)"
inside=/engine/bin/python
native="$(readlink "$site/bin/python")"
test -n "$native"
test "$native" = "$base/bin/$(basename "$native")"
test -d "$base/lib" && test -e "$native" && test -s "$site/pyvenv.cfg"
mounts=(--ro-bind /usr /usr --ro-bind /etc /etc --ro-bind /sys /sys --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --dir /tmp/guest --dir /tmp/guest/run)
python=(--ro-bind "$site" /engine --ro-bind "$(realpath "$native")" "$native" --ro-bind "$(realpath "$base/lib")" "$base/lib")
opts=(--unshare-all --die-with-parent --new-session --clearenv --setenv HOME /tmp/guest --setenv XDG_RUNTIME_DIR /tmp/guest/run --setenv LANG C.UTF-8 --setenv TZ UTC --setenv PYTHONDONTWRITEBYTECODE 1 --setenv OPENBLAS_NUM_THREADS 1 --setenv OMP_NUM_THREADS 2 --setenv PATH /usr/bin:/bin --setenv BP "$inside" --setenv LIBGL_ALWAYS_SOFTWARE 1)
test "$#" = 1 || { echo "Usage: source/rebuild.sh NEW_OUTPUT_DIRECTORY (absolute)" >&2; exit 2; }
[[ $1 == /* ]] || { echo 'Output path must be absolute' >&2; exit 2; }
out=$(realpath -m -- "$1")
[[ "$out" != "$PWD" && "$out" != "$PWD/"* && ! -e "$out" && ! -L "$out" ]] || { echo 'Choose a new directory outside this project.' >&2; exit 2; }
test -z "$(find source assets/island assets/textures -type l -print -quit)"
test ! -L references/sky2.hdr
sha256sum --quiet -c source/inputs.sha256
mkdir -m 700 -- "$out"
mkdir "$out/work"
bwrap "${opts[@]}" "${mounts[@]}" "${python[@]}" --setenv NUMPY_PY "$native" \
    --ro-bind "$PWD/source" /copy/take/source \
    --ro-bind "$PWD/references/sky2.hdr" /copy/references/sky2.hdr \
    --ro-bind "$PWD/assets/textures" /copy/take/assets \
    --ro-bind "$PWD/assets/island" /copy/island/assets \
    --ro-bind "$PWD/source/island" /copy/island/source \
    --bind "$out/work" /copy/take/.work --chdir /copy /bin/bash -euc '
    test "$HOME" = /tmp/guest && test ! -e /media
    test -z "$(find /copy -iname "*.blend*" -o -iname "*.npz")"
    test -z "$(ls -A take/.work)"
    sha256sum take/source/inputs.sha256 > take/.work/manifest.sha256
    echo "No supplied scenes or geometry caches. Empty workspace, isolated HOME, no network."
    "$BP" -B -c "import bpy,numpy,sys;print(sys.version,bpy.app.version,numpy.__version__)"
    "$NUMPY_PY" -B -c "import numpy,scipy;print(numpy.__version__,scipy.__version__)"
    mkdir master validation island/calibration island/validation
    cp -r take/source/calibration take/calibration
    "$BP" -Bu take/source/layout/make.py
    "$BP" -Bu island/source/restore.py save
    cmp island/calibration/path.json take/calibration/path.json
    "$BP" -Bu take/source/finishing/refit.py island/Miriandhoo.blend island/canopy.blend
    "$BP" -Bu take/source/finishing/vessels.py island/canopy.blend take/.work/island.blend
    cp island/canopy.json take/.work/canopy.json
    cd take
    source/build_final.sh
    cmp .work/timeline.json calibration/timeline.json
    sha256sum --quiet -c calibration/sea.sha256
    "$BP" -B -u source/complete.py
    (cd .. && sha256sum --quiet -c take/.work/manifest.sha256)
    sha256sum ../master/Miriandhoo.blend ../island/Miriandhoo.blend ../island/canopy.blend .work/island.blend .work/platter.npz > .work/generated.sha256
    echo "Verified camera timeline, route, dish geometry and nine generated sea fields."
'
mv -T "$out/work/compact/Miriandhoo.blend" "$out/Miriandhoo.blend"
sha256sum "$out/Miriandhoo.blend"
