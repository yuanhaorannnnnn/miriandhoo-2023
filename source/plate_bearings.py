"""Recheck each active support point in the *rendered triangle meshes*.
Sampling vertices alone can miss a contact between an edge of a handle and
the lip, where neither surface has a vertex. The solver supplies XY only;
the two heights, support neighbourhood and clearances are read independently.
"""
import sys,json,hashlib,math
from pathlib import Path
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from on_plate import extract,analyze,sha
def bearings(data,proposed,raw):
    x,t,n,r,g=data
    v=proposed['fit']
    basis=math.pi/2+.037+.424
    c,s=math.cos(basis),math.sin(basis)
    turn=np.array([[c,-s],[s,c]])
    # b=0 includes all garnishes. The plate, leaf and side items are
    # stationary supports. Intersect the upper and lower faces separately.
    trees={}
    for k in range(5):
        chosen=t[(g==k)|((g==5)&(k==0))]
        start=chosen.min()
        trees[k]=BVHTree.FromPolygons(x[start:chosen.max()+1],chosen-start,all_triangles=True)
    result=[]
    balance=np.zeros((5,3),float)
    for q in v['support']:
        k,j=q['lower'],q['upper']
        xy=(np.array([q['x'],q['y']])@turn.T)*.001+[.257,-.013]
        a=raw[j-1]
        assert a['id']==j
        z=[]
        for step in [0.,.000001,.000004,.000008,.000016,.000032,.000064,.0001]:
            for angle in range(12 if step else 1):
                theta=angle*(math.pi/6)
                p=xy+step*np.array([math.cos(theta),math.sin(theta)])
                base=trees[k].ray_cast((*p,.14),(0.,0.,-1.),.235)[0]
                underside=trees[j].ray_cast((*p,-.05),(0.,0.,1.),.19)[0]
                if base is None or underside is None:continue
                z.append((float((underside.z-base.z)*1000.),float(step*1000),float(base.z*1000)))
        assert z,(k,j,q)
        nearest=min(z)
        along=float((xy-a['centre_proxy'][:2])@a['axis'][:2])*1000
        balance[j]+=np.array([*xy,1.])*q['load']
        balance[k]-=np.array([*xy,1.])*q['load']
        result.append(dict(lower=k,upper=j,proposed_xy_mm=[q['x'],q['y']],weight=q['load'],vertical_mm=nearest[0],offset_mm=nearest[1],surface_mm=nearest[2],along_mm=along))
    stable=True;errors=[]
    for k in range(1,5):
        proxy=raw[k-1]['centre_proxy']
        vector=balance[k]-[*proxy[:2],1.]
        errors.append(dict(rod=k,weight_error=float(abs(vector[2])),axis_error_mm=float(1000*np.linalg.norm(vector[:2]))))
        dots=[s['along_mm'] for s in result if s['upper']==k and 0.<s['vertical_mm']<.5]
        if not dots or not min(dots)<0<max(dots):stable=False
        if abs(vector[2])>.00001 or 1000*np.linalg.norm(vector[:2])>.01:stable=False
    return dict(points=result,moments=errors,axial_support=stable,all_clear=all(.0<z['vertical_mm']<.25 for z in result),
         proxy='Mean of meat vertices. Unit vertical load per skewer, moment around local XY axes. Not a friction or soft body simulation.')
def main(master,settings,out):
    assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    s=next(c for c in bpy.data.scenes if c.name.startswith('Stills'))
    bpy.context.window.scene=s;s.frame_set(1668)
    bpy.context.view_layer.update()
    data=extract(s);raw=analyze(*data)
    tests=bearings(data,json.loads(settings.read_text()),raw)
    output=dict(master=sha(master),pose=sha(settings),script=sha(Path(__file__)),frame=s.frame_current,sticks=raw,measurements=tests)
    out.write_text(json.dumps(output,indent=1,ensure_ascii=False)+'\n')
    assert all(not c['crossings']for q in raw for c in q['contacts'])
    print('SUPPORTS',len(tests['points']),tests['axial_support'],tests['all_clear'])
    assert tests['axial_support']and tests['all_clear']
if __name__=='__main__':main(*(Path(x).resolve()for x in sys.argv[1:4]))
