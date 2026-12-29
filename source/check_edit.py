"""Read-only film proof against the opened actions. Verify gaze, exposure,
frame times, actual crossings of tray, bird, cooker and the three skies."""
from pathlib import Path
import bpy,json,sys,math
from mathutils import Vector,Quaternion
import numpy as np
path,side,dest=map(Path,sys.argv[1:4])
bpy.ops.wm.open_mainfile(filepath=str(path.resolve(strict=True)),load_ui=False,use_scripts=False)
s=bpy.context.scene;d=bpy.data
lib=next(sc for sc in d.scenes if sc.name.startswith("Stills"))
tour=next(sc for sc in d.scenes if sc.name.startswith("Walk"))
cam=s.camera
plan=json.loads(side.read_text())
lo,hi=s.frame_start,s.frame_end
cuts=plan["cuts"]
failures=[]
def ok(x,text):
    if not x:failures.append(text)
def ch(o):return o.animation_data.action.fcurves
def value(o,key,n=0):return ch(o).find(key,index=n)
def expo(scene,t):return value(scene,'view_settings.exposure').evaluate(t)
def track(o,prop,n,times):
    fcs=[value(o,prop,j) for j in range(n)]
    return np.array([[fc.evaluate(t) for fc in fcs]for t in times])
ok(lo==plan['frame_start'] and hi==plan['frame_end'] and plan['length']==hi-lo+1,'numbered frames')
ok(s.render.fps==24 and s.render.fps_base==1.,'rate')
ok(tour.frame_start==2501 and tour.frame_end==15087,'room-to-Hawker')
ok(len(lib.objects)>9500 and len(tour.objects)>9500,'island links')
ok(sum('Print frame' in o for o in lib.objects if o.type=='CAMERA')==len(plan['prints']),'library size')
ok(len(s.timeline_markers)==len(cuts),'scene markers')
for name in ('146 / Ripple • infinity','Hawker / Teak table 02','Island / Beach and paths','Hawker / The crossing'):
    ok(s.objects[name]==lib.objects[name]==tour.objects[name],name+' sharing')
report=dict(scene=s.name,camera=cam.name,stills=lib.name,walk=tour.name,first=lo,last=hi,frames=hi-lo+1,fps=s.render.fps,failures=failures,shots=[],events={})
cutsby={c['name']:c for c in cuts}
starts=set(c['begin'] for c in cuts)
for curve in list(ch(cam))+list(ch(cam.data)):
    for k in curve.keyframe_points:
        if int(k.co.x)+1 in starts:ok(k.interpolation=='CONSTANT','cut '+str(k.co.x))
def obj_value(ob):
    return value(d.objects[ob],'hide_render')
bird=obj_value('Hawker / The crossing')
wok=obj_value('Hawker / A moment at the wok')
oil=value(d.objects['Hawker / Light on utensils'].data,'energy')
tray=[obj_value(o.name)for o in d.objects if o.parent and o.parent.name=='146 • Floating breakfast']
ok(len(tray)>5,'tray parts')
world=s.world.node_tree
sky=[value(world,world.nodes[n].outputs[0].path_from_id('default_value'))for n in ['Rain curtain','Fair-weather filling','Morning break','Blue hour factor']]
before=lo-1
for c in cuts:
    first=c['begin'];last=c['finish'];times=list(range(first,last+1))
    ok(before+1==first,'continuity '+c['name'])
    before=last
    p=track(cam,'location',3,times);q=track(cam,'rotation_quaternion',4,times)
    f=track(cam.data,'dof.focus_distance',1,times)
    w=track(cam.data,'lens',1,times)
    dxyz=np.diff(p,axis=0)
    speed=np.linalg.norm(dxyz,axis=1)*24
    q/=np.linalg.norm(q,axis=-1)[:,None]
    dot=np.sum(q[:-1]*q[1:],axis=-1)
    turn=np.degrees(2*np.arccos(np.clip(dot,0.,1.)))*24
    ok(np.all(dot>.99929) and max(turn)<78.,c['name']+' sudden camera rotation')
    ok(np.ptp(w)<.00001 and np.min(f)>.189,c['name']+' optics')
    ok(max(speed)<1.13 and max(speed)>.003,c['name']+' travel speed')
    for t,k in zip((0,len(times)-1,c['event']-first),('open','close','gaze')):
        ok(np.linalg.norm(p[t]-c[k]['xyz'])<.00012,c['name']+' '+k)
    exp=expo(lib,c['ref'])
    for k in (first,c['event'],last):
        ok(abs(expo(s,k)-exp)<.0001,c['name']+' exposure')
        ok(all(abs(a.evaluate(c['ref'])-a.evaluate(k))<.0001 for a in sky),c['name']+' sky')
    report['shots'].append(dict(name=c['name'],range=[first,last],seconds=round(len(times)/24,5),travel_m=round(float(np.sum(speed)/24),5),max_m_s=round(float(max(speed)),4),max_deg_s=round(float(max(turn)),4),focal_mm=round(float(w.min()),4),focus_m=[round(float(f.min()),3),round(float(f.max()),3)],exposure_EV=round(exp,4)))
def interval(fc):
    seq=[k for k in range(lo,hi+1) if fc.evaluate(k)<.5]
    if not seq:return []
    ok(len(seq)==seq[-1]-seq[0]+1,'visibility breaks')
    return [seq[0],seq[-1]]
for k,curve in [('bird',bird),('flash',wok),('tray',tray[0])]:report['events'][k]=interval(curve)
for t in tray:ok(interval(t)==[cutsby['breakfast'][v]for v in ('begin','finish')],'tray timing')
for tag,name,x,y in [('bird','look',-26,27),('flash','wok',-30,30)]:
    c=cutsby[name]
    ok(report['events'][tag]==[c['event']+x,c['event']+y],tag+' timing')
    ok(c['begin']<=c['event']+x<=c['event']+y<=c['finish'],tag+' edit')
power=np.array([oil.evaluate(k)for k in range(lo,hi+1)])
peak=lo+int(np.argmax(power))
report['events']['burner_peak_frame']=peak
ok(abs(peak-cutsby['wok']['event'])<=3 and np.max(power)>8 and np.min(power)>-.01,'burner light')
# Project on the native lens. Require the bird to enter and exit the crop
# naturally instead of popping into view when the visibility key switches.
o=d.objects['Hawker / The crossing']
a,b=report['events']['bird']
bounds=[];seen=[]
for f in range(a,b+1):
    s.frame_set(f)
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=ob.data
    q=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',q.ravel())
    view=np.array(cam.matrix_world.inverted()@ob.matrix_world)
    p=q@view[:3,:3].T+view[:3,3]
    xy=p[:,:2]*cam.data.lens/36./(-p[:,2:3])
    xy[:,0]+=.5;xy[:,1]=.5-xy[:,1]*16/9
    mn=xy.min(0);mx=xy.max(0)
    visible=bool(np.all(mn<1) and np.all(mx>0))
    if visible:seen.append(f)
    if f in (a,b,cutsby['look']['event']):bounds.append(dict(frame=f,visible=visible,low=mn.round(5).tolist(),high=mx.round(5).tolist()))
report['events']['bird_box']=bounds
report['events']['inside_picture']=seen
ok(bool(seen) and not bounds[0]['visible'] and not bounds[-1]['visible'] and bounds[1]['visible'],'bird enters frame naturally')
ok(sum(len(range(c['begin'],c['finish']+1))for c in cuts)==hi-lo+1,'edit length')
dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(frames=hi-lo+1,failures=failures,events=report['events']),ensure_ascii=False))
sys.exit(bool(failures))
