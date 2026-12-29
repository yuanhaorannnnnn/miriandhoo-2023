"""Read only. Check actual mesh contacts, including loose crumbs and
backing handles, not just the idealised rod. Distances are sampled, NOT a
rigid body or deformation calculation. Coordinates: metres inside the dish.
Usage with bpy: source/on_plate.py MASTER OUT_JSON [--geometry OUT_NPZ]
"""
from pathlib import Path
import os,sys,json,hashlib,math
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extract(s):
    o=next(o for o in s.objects if o.name.startswith('Beach table / Satay'))
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    assert max(abs(o.matrix_world.to_3x3()[2][i])for i in range(2))<.00001
    xyz=np.empty((len(m.vertices),3),dtype='f')
    tris=np.empty((len(m.loop_triangles),3),dtype='i')
    m.vertices.foreach_get('co',xyz.ravel())
    m.loop_triangles.foreach_get('vertices',tris.ravel())
    materials=np.array([m.materials[t.material_index].name for t in m.loop_triangles])
    sign=tris[materials=='Bamboo sticks']
    bars=np.unique(sign)
    assert len(bars)==4*48
    a=bars.reshape(4,48)
    assert np.all(np.diff(a,axis=1)==1)
    begins=a[:,0]
    end=tris[materials=='Steamed rice'].min()
    assert end>begins[-1]
    ranges=np.r_[0,begins,end,len(xyz)]
    group=np.searchsorted(ranges[1:],tris,side='right')
    assert np.all(group[:,0]==group[:,1]) and np.all(group[:,0]==group[:,2])
    return xyz,tris,materials,ranges,group[:,0]

def analyze(x,tr,names,ranges,g):
    mass=[]
    trees=[];boxes=[]
    for k,(i,j)in enumerate(zip(ranges,ranges[1:])):
        mesh=tr[g==k]
        pts=x[i:j]
        tree=BVHTree.FromPolygons(pts,mesh-i,all_triangles=True)
        trees.append(tree)
        boxes.append((pts.min(0),pts.max(0)))
    for a in range(1,5):
        i,j=ranges[a:a+2]
        stem=x[i:i+48].reshape(4,12,3).mean(1)[::3]
        centre=np.mean(stem,axis=0)
        axis=stem[1]-stem[0];axis[2]=0.
        axis/=np.linalg.norm(axis)
        parts=tr[(g==a)&(names=='Grilled chicken')]
        average=x[np.unique(parts)].mean(0)
        contacts=[]
        lo,hi=boxes[a]
        for b in range(6):
            if b==a:continue
            u,v=boxes[b]
            if np.any(np.minimum(hi,v)-np.maximum(lo,u)<-.006):continue
            inter=len(trees[a].overlap(trees[b]))
            pairs=[]
            # Underside vertices onto the dish, then dish vertices up onto
            # the underside. The latter catch supports between two vertices.
            for left,right,sign,dlo,dhi in [(a,b,-1,u,v),(b,a,1,lo,hi)]:
                p=x[ranges[left]:ranges[left+1]]
                ok=np.all((p>=dlo-[.00001,.00001,.006])&(p<=dhi+[.00001,.00001,.006]),1)
                for xyz in p[ok]:
                    hit=trees[right].ray_cast(xyz,(0,0,sign),.006)
                    if hit[0]is None:continue
                    pairs.append([*xyz,hit[3]])
            if not pairs:
                if inter:contacts.append(dict(support=int(b),crossings=inter,range_mm=None))
                continue
            hits=np.array(pairs)
            which=hits[:,3].argmin()
            distances=(hits[:,:3]-average)@axis*1000
            intervals={}
            for tolerance in [.15,.5,1.,2.,4.]:
                t=distances[hits[:,3]<=tolerance*.001]
                if t.size:intervals[str(tolerance)]=[round(q,3)for q in (float(t.min()),float(t.max()))]
            contacts.append(dict(support=int(b),crossings=inter,nearest_mm=round(hits[which,3]*1000,5),
                    along_mm=round(distances[which],3),p_mm=(1000*hits[which,:3]).round(4).tolist(),range_mm=intervals))
        mass.append(dict(id=a,vertices=int(j-i),centre_proxy=average.tolist(),axis=axis.tolist(),contacts=contacts))
    return mass
if __name__=='__main__':
    src,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
    assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    s=next(c for c in bpy.data.scenes if c.name.startswith('Stills'))
    bpy.context.window.scene=s
    s.frame_set(1668)
    bpy.context.view_layer.update()
    x,t,n,r,g=extract(s)
    print('DISH',x.shape,t.shape,r,flush=True)
    if len(sys.argv)>4 and sys.argv[3]=='--geometry':np.savez(sys.argv[4],x=x,t=t,n=n,r=r,g=g)
    report=analyze(x,t,n,r,g)
    result=dict(master=sha(src),script=sha(Path(__file__)),frame=s.frame_current,sticks=report,
                definition='0 plate and leaf, sauce cup and sauce, 1..4 skewers in generation order, 5 garnish. Signed axis relative to mean of meat vertices, positive toward the point. Not a centre-of-mass solution.')
    out.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    for e in report:print(e['id'],[(p['support'],p.get('nearest_mm'),p.get('along_mm'),p['range_mm'].get('1.0')if p['range_mm']else None) for p in e['contacts']])
