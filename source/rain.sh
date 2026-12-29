#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"/..
umask 077
mkdir -p .work assets
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp source/rain.cpp -o .work/march
w=${1:-9216}; h=${2:-1792}
OMP_NUM_THREADS=${CLOUD_CORES:-4} nice -n 12 taskset -c 18,22,26,30 .work/march "$w" "$h" "${3:-4}" "${4:-0.021}" .work/radiance.f32
OPENCV_IO_ENABLE_OPENEXR=1 python3 - "$w" "$h" <<'PY'
import cv2,sys,numpy as np
w,h=map(int,sys.argv[1:])
a=np.fromfile('.work/radiance.f32','f').reshape((h,w,3))
assert np.isfinite(a).all()
a=np.maximum(0,a)
print('sky range',a.min(),a.max(),a.shape)
assert cv2.imwrite('.work/shelf.exr',a[:,:,::-1],[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF])
from pathlib import Path
Path('.work/shelf.exr').replace('assets/shelf.exr')
PY
