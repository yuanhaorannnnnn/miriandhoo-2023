"""Measure the portions of all four handles that extend over other objects
at the actual close-up time. Compare the actual first 360 bamboo vertices
of each skewer with every other place-setting triangle under and beside it.
This is a same-mesh clearance test, not a rigid-body simulation.
Run in bpy: over_plate.py MASTER PLATE_JSON NEW_REPORT
"""
from pathlib import Path
import json,sys
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from plate_pose import dish,sha
def mesh(o,dg):
    src=o.evaluated_get(dg)
    m=src.data
    v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
    t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
    matrix=np.asarray(src.matrix_world,dtype='d')
    return v@matrix[:3,:3].T+matrix[:3,3],t,m
def inspect(master,config,report):
    assert not report.exists()
    note=json.loads(config.read_text())
    bpy.ops.wm.open_mainfile(filepath=str(master.resolve(strict=True)),load_ui=False,use_scripts=False)
    bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('Stills'))
    s=bpy.context.scene;s.frame_set(1668)
    dg=bpy.context.evaluated_depsgraph_get()
    source=dish()
    v,t,m=mesh(source,dg)
    assert len(v)==note['ranges'][-1] and not source.hide_render
    parts=[o for o in s.objects if o.type=='MESH' and o!=source and not o.hide_render
        and (o.name.startswith('Beach table / ') or o.name.startswith('Hawker / Tableware 02')or o.name.startswith('Hawker / Teak table 02'))]
    assert len(parts)>=3
    points=[];faces=[];domains=[];begin=0
    for o in parts:
        x,b,k=mesh(o,dg)
        if not len(b):continue
        points.append(x);faces.append(b+begin);begin+=len(x)
        keys=[a.name for a in k.materials]
        domains.extend([(o.name,keys[u.material_index])for u in k.loop_triangles])
    other=BVHTree.FromPolygons(np.vstack(points),np.vstack(faces),all_triangles=True)
    result=dict(master=sha(master),script=sha(Path(__file__)),pose=sha(config),objects=[o.name for o in parts],
        frame=s.frame_current,triangles=len(domains),handles=[])
    for n,lo in enumerate(note['ranges'][1:5],1):
        hi=lo+360;xyz=v[lo:hi];tri=t[(t[:,0]>=lo)&(t[:,0]<hi)]
        assert tri.min()>=lo and tri.max()<hi
        own=BVHTree.FromPolygons(xyz,tri-lo,all_triangles=True)
        cross=own.overlap(other)
        small=min((q[-1],j,q[2])for j,x in enumerate(xyz)if (q:=other.find_nearest(x))[0]is not None)
        down=[(q[-1],j,q[2])for j,x in enumerate(xyz)if (q:=other.ray_cast(x,Vector((0.,0.,-1.)),.2))[0]is not None]
        count=len(down)
        def point(triple):
            z,k,p=triple
            return dict(vertex=int(k+lo),mm=round(1000*float(z),5),object=domains[p][0],surface=domains[p][1])
        row=dict(handle=n,triangles=len(tri),intersections=len(cross),vertices=len(xyz),down_hits=count,nearest=point(small),below=point(min(down))if count else None)
        print(row,flush=True)
        result['handles'].append(row)
    with report.open('x')as f:f.write(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    assert all(x['intersections']==0 and x['nearest']['mm']>.01 for x in result['handles'])
if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))
