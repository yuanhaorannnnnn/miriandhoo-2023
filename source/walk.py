"""Independent path clearance in a clean process, units in metres.
Checks floor support as well as a finite set of body sections. This is visual
QA for placement. It does not simulate human locomotion or physics.
"""
import sys,json,math,bpy
from pathlib import Path
import numpy as np
from mathutils import Vector as V
args=sys.argv[1:]
home=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()),load_ui=False,use_scripts=False)
s=next(sc for sc in bpy.data.scenes if sc.name.startswith("Walk"))
bpy.context.window.scene=s
s.frame_set(s.frame_start)
dg=bpy.context.evaluated_depsgraph_get()
routefile=Path(args[1]) if len(args)>1 else home/'calibration/path.json'
savefile=Path(args[2]) if len(args)>2 else home/'validation/clearance.json'
pts=list(map(V,json.loads(routefile.read_text())))
max_step=.071
offsets=[-.306,-.22,-.11,0.,.11,.22,.306]
def cast(p,axis,d):
    return s.ray_cast(dg,p,axis,distance=d)
def surface(p,tangent):
    q=p+V((0,0,.311))
    hit=cast(q,(0,0,-1),.585)
    if hit[0] and hit[1].z>p.z-.035:return hit
    # Permit a plank joint narrower than the foot. Never bridge a missing board.
    for d in (.034,-.034):
        b=cast(q+tangent*d,(0,0,-1),.585)
        if b[0] and (not hit[0] or b[1].z>hit[1].z):hit=b
    return hit
def xyz(p):return [round(x,4) for x in p]
def inspect():
    found={};drop=[];distances=[];surface_z=[];gaps=[];prev=None;edges=[];sections=[];count=0
    support_count=0;floor_types={}
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        d=b-a;length=d.length
        tangent=V((d.x,d.y,0.)).normalized()
        v=V((-tangent.y,tangent.x,0))
        n=max(1,math.ceil(length/max_step));section=[]
        for j in range(n+(i==len(pts)-2)):
            p=a.lerp(b,j/n)
            count+=1
            low=p.z
            for k in (0,-.151,.151):
                hit=surface(p+v*k,tangent)
                support_count+=1
                if not hit[0]:
                    drop.append([i,j,k,xyz(p)])
                    continue
                h=hit[1].z
                if abs(h-p.z)>.115:gaps.append([i,j,k,round(h-p.z,3),hit[4].name])
                if not k:
                    low=h
                    if prev is not None and abs(prev-h)>.055:
                        edges.append([i,j,round(h-prev,4),hit[4].name])
                    prev=h;section.append(h-p.z);surface_z.append(h-p.z)
                    nm=hit[4].name;floor_types[nm]=floor_types.get(nm,0)+1
            # Steps below 17 cm are measured separately. Sample the whole body
            # above the foot, both sides of the shoulders and the head.
            for k in offsets:
                q=p+v*k
                foot=.071 if abs(k)<.19 else .171
                q.z=max(low,p.z-.068)+foot
                hit=cast(q,(0,0,1),1.938-foot)
                if hit[0]:
                    item=hit[4].name
                    found.setdefault(item,[]).append([i,j,k,xyz(hit[1])])
        distances.append(length)
        sections.append([i,n,round(length,4),round(min(section),5) if section else None,round(max(section),5) if section else None])
        if i%35==0:print("Segment",i,"stations",count,flush=True)
    peaks=[e for e in edges if abs(e[2])>.181]
    r=dict(scene=s.name,frame=s.frame_current,route_m=round(sum(distances),4),sections=len(pts)-1,centres=count,
           floor_probes=support_count,body_probes=len(offsets)*count,max_station_step_m=max_step,
           transverse_offsets_m=offsets,head_m=1.938,feet=drop,body=found,large_step=peaks,
           step_detail=edges,foot_minus_design_over_115mm=gaps,
           support_surfaces=floor_types,section_detail=sections)
    savefile.parent.mkdir(parents=True,exist_ok=True)
    savefile.write_text(json.dumps(r,indent=1))
    print("RESULT",len(pts),sum(distances),count,len(drop),
          [(key,len(val),val[0][:3]) for key,val in found.items()][:24],
          len(peaks),len(gaps),edges[:9],flush=True)
    return 2 if found or drop or peaks else 0
sys.exit(inspect())

