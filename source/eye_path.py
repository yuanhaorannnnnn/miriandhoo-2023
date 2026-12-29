"""Evaluate all original walk camera centres and instance transforms from a
single daylight snapshot. Probe three heights along the real action, including
in-between frames. Distances are to static mesh surfaces, not dynamic physics."""
from collections import defaultdict
from pathlib import Path
import hashlib,json,sys,time,bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
master,out=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(master.resolve(strict=True)),load_ui=False,use_scripts=False)
s=next(u for u in bpy.data.scenes if u.name.startswith('Walk'))
bpy.context.window.scene=s
s.frame_set(s.frame_start)
deps=bpy.context.evaluated_depsgraph_get()
camera=s.camera
assert not camera.parent and not camera.constraints and camera.type=='CAMERA'
frames=np.arange(s.frame_start,s.frame_end+1)
curves=[camera.animation_data.action.fcurves.find('location',index=i) for i in range(3)]
eye=np.array([[f.evaluate(int(t)) for f in curves]for t in frames])
assert eye.shape==(12587,3)
limits=[('eyes',.0,.147),('upper',.227,.283),('lower',.763,.224)]
radius=.682
origins=np.concatenate([eye-[0,0,v]for _,v,_ in limits])
minima=np.full(len(origins),radius)
nearest=['']*len(origins)
neari=[False]*len(origins)
# Spatial bins bound the broad-phase cost for the many scene instances.
bucket=56
runs=[origins[i:i+bucket]for i in range(0,len(origins),bucket)]
low=np.asarray([g.min(0) for g in runs])-radius
high=np.asarray([g.max(0) for g in runs])+radius
candidates=defaultdict(list)
count=instances=0
for item in deps.object_instances:
    o=item.object
    if o.type!='MESH' or not item.show_self or o.hide_render:continue
    count+=1;instances+=int(item.is_instance)
    mat=item.matrix_world.copy()
    m=np.array(mat)
    b=np.array(o.bound_box)@m[:3,:3].T+m[:3,3]
    lo,hi=b.min(0),b.max(0)
    test=np.nonzero(np.all((lo<=high)&(hi>=low),axis=1))[0]
    if not len(test):continue
    ids=np.concatenate([np.where(np.all((t>=lo-radius)&(t<=hi+radius),axis=1))[0]+j*bucket for j in test for t in [runs[j]]])
    if not len(ids):continue
    candidates[o.data.as_pointer()].append((mat,o.original,bool(item.is_instance),ids))
print('broad phase',count,instances,len(candidates),sum(map(len,candidates.values())),flush=True)
narrow=0;scaleds=set()
for group in candidates.values():
    mesh=BVHTree.FromObject(group[0][1],deps)
    for mat,o,inst,ids in group:
        inv=mat.inverted_safe()
        scales=np.linalg.svd(np.array(inv)[:3,:3],compute_uv=False)
        factor=max(scales)
        if max(scales)>min(scales)*1.00001:scaleds.add(o.name)
        for j in ids:
            v=Vector(origins[j])
            p,n,poly,d=mesh.find_nearest(inv@v,float(minima[j]*factor))
            narrow+=1
            if p is None:continue
            metres=(v-mat@p).length
            if metres<minima[j]:
                minima[j]=metres;nearest[j]=o.name;neari[j]=inst
    del mesh
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
summary=dict(master=digest(master),scene=s.name,snapshot=s.frame_current,first=int(frames[0]),last=int(frames[-1]),walk_frames=len(frames),max_step_m=float(np.linalg.norm(np.diff(eye,axis=0),axis=1).max()),mesh_occurrences=count,instance_occurrences=instances,
    evaluated_meshes=len(candidates),occurrences=sum(map(len,candidates.values())),surface_queries=narrow,search_m=radius,nonuniform=sorted(scaleds),probes=[])
assert not scaleds,scaleds
for i,(key,down,r)in enumerate(limits):
    start=i*len(frames);row=minima[start:start+len(frames)]
    def describe(j):return dict(frame=int(frames[j]),m=round(float(row[j]),6),surface=nearest[start+j],instance=neari[start+j])
    k=int(row.argmin())
    extrema=np.where((row<=np.roll(row,1))&(row<np.roll(row,-1))&(row<radius))[0]
    trials=sorted(extrema,key=lambda v:row[v])
    seen=set();show=[]
    for j in [k,*trials]:
        nm=nearest[start+j]
        if nm in seen:continue
        show.append(describe(j));seen.add(nm)
        if len(show)==18:break
    measure=dict(part=key,down_m=down,test_radius_m=r,
        nearest=describe(k),inside=int((row<r).sum()),minimum_margin_m=round(float(row[k]-r),5),closest_per_object=show)
    summary['probes'].append(measure)
    print(key,measure['nearest'],'inside',measure['inside'],flush=True)
out.write_text(json.dumps(summary,indent=1,ensure_ascii=False)+'\n')
sys.exit(int(any(v['inside'] for v in summary['probes'])))
