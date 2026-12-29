"""Reopen the whole mesh and measure the visible plumeria against actual sand.
Only the assembled, already transformed geometry is used. No idealised plane.
The test evaluates geometric contacts. No estimate of masses or dynamics."""
import sys,json,hashlib,bpy
from pathlib import Path
import numpy as np
from mathutils import Vector
p=Path(sys.argv[1]).resolve()
dst=Path(sys.argv[2]);assert not dst.exists()
with p.open('rb')as f:expected=hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
sc=next(sc for sc in bpy.data.scenes if sc.name.startswith('Stills'))
bpy.context.window.scene=sc
sc.frame_set(1364)
bpy.context.view_layer.update()
m=next(x for x in sc.objects if x.name.startswith('Shore path / The wind brought these'))
g=sc.objects['Island / Beach and paths']
t=g.matrix_world.inverted()@m.matrix_world
n=len(m.data.vertices)
xyz=np.empty(n*3,'f')
m.data.vertices.foreach_get('co',xyz)
xyz=xyz.reshape(-1,3)
fall=np.empty(n*3,'f')
m.data.attributes['Fall'].data.foreach_get('vector',fall)
seed=fall.reshape(-1,3)[:,2]
runs=np.r_[0,np.nonzero(np.diff(seed)!=0.)[0]+1,len(seed)]
flowers=[]
def measure(a,b):
    coords=np.asarray([t@Vector(q)for q in xyz[a:b]],dtype=np.float64)
    delta=[]
    for x,y,z in coords:
        ok,at,normal,f=g.ray_cast((x,y,4.5),(0,0,-1),distance=8.)
        assert ok
        delta.append((z-at[2])*1000.)
    z=np.asarray(delta)
    # Distinct portions of the object at or below the surface. In the
    # model these are partly embedded in a shallow layer of loose sand.
    touches=coords[z<=0.,:2]
    span=max((float(np.max(np.linalg.norm(touches-x,axis=1)))for x in touches),default=0.)
    petal=[float(z[i*345:(i+1)*345].min())for i in range(5)]
    return dict(seed=round(float(seed[a]),6),vertices=int(b-a),min_mm=round(float(z.min()),5),
       petals_mm=np.round(petal,4).tolist(),stem_mm=round(float(z[5*345:].min()),5),
       contacts=len(touches),support_span_mm=round(1000.*span,3),
       extent_mm=np.round(np.ptp(coords,axis=0)*1000.,2).tolist())
for a,b in zip(runs,runs[1:]):
    if b-a<1725:continue
    record=measure(a,b)
    print('PLUMERIA',record,flush=True)
    flowers.append(record)
res=dict(master=expected,frame=sc.frame_current,surface=g.name,litter=m.name,flowers=flowers)
assert len(flowers)==15
assert all(-1.4<v['min_mm']<-.90 and v['contacts']>=1 for v in flowers)
dst.write_text(json.dumps(res,indent=1,ensure_ascii=False)+'\n')
