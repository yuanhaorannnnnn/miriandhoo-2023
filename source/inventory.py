"""Read only. Compare the loaded scenes and evaluate every native camera frame.
Usage under bpy: inventory.py FILE.blend timeline.json OUTPUT_DIRECTORY
The camera projection table supports the illustrated route in the viewing notes.
"""
import bpy,sys,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
blend,plan,out=map(lambda p:Path(p).resolve(),sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
def dump(filename,obj):(out/filename).write_text(json.dumps(obj,indent=1,ensure_ascii=False)+'\n')
def digest(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
t=json.loads(plan.read_text())
s=bpy.context.scene
w=bpy.data.scenes[t['walk']['scene']]
lib=bpy.data.scenes[t['library']]
film=s.camera
walk=w.camera
assert s.name==t['film_scene'] and (s.frame_start,s.frame_current,s.frame_end)==(t['frame_start'],t['home'],t['frame_end'])
assert (w.frame_start,w.frame_end)==(t['walk']['start'],t['walk']['end'])
assert (s.render.fps,w.render.fps)==(24,24)
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
def scene_record(scene):
 return {'objects':len(scene.objects),'active_camera':scene.camera.name,'range':[scene.frame_start,scene.frame_end],
         'fps':scene.render.fps,'resolution':[scene.render.resolution_x,scene.render.resolution_y],
         'engine':scene.render.engine,'device':scene.cycles.device,'markers':len(scene.timeline_markers)}
report={'master_sha256':digest(blend),'bpy':bpy.app.version_string,'scenes':{o.name:scene_record(o) for o in [s,w,lib]}}
g=[set(a.as_pointer() for a in sc.objects if a.type=='MESH') for sc in (s,w,lib)]
assert g[0]==g[1]==g[2] and g[0]
report['geometry']={'shared_mesh_objects':len(g[0]),'distinct_meshes':len(bpy.data.meshes),'base_vertices':sum(len(m.vertices) for m in bpy.data.meshes),'base_faces':sum(len(m.polygons)for m in bpy.data.meshes),'materials':len(bpy.data.materials),'shape_keys':len(bpy.data.shape_keys),'actions':len(bpy.data.actions),'collections':len(bpy.data.collections),'lights':len(bpy.data.lights),'fonts':[v.name for v in bpy.data.fonts]}
report['images']={i.name:{'dimensions':list(i.size),'sha256':hashlib.sha256(i.packed_file.data).hexdigest()} for i in bpy.data.images if i.packed_file}
assert len(report['images'])>=44
report['auxiliary']={'sounds':len(bpy.data.sounds),'movie_clips':len(bpy.data.movieclips),'linked_libraries':len(bpy.data.libraries),'volumes':len(bpy.data.volumes),'external_cache':len(bpy.data.cache_files),'startup_texts':[v.name for v in bpy.data.texts if v.use_module],'paths':list(bpy.utils.blend_paths(absolute=False,packed=False))}
assert not any(report['auxiliary'].values()),report['auxiliary']
def channels(o,key,n,frames):
 curves=o.animation_data.action.fcurves
 return np.asarray([[curves.find(key,index=i).evaluate(int(f)) for i in range(n)] for f in frames])
def motion(o,start,end):
 frames=range(start,end+1);pos=channels(o,'location',3,frames);q=channels(o,'rotation_quaternion',4,frames)
 unit=q/np.linalg.norm(q,axis=1)[:,None]
 travel=np.linalg.norm(np.diff(pos,axis=0),axis=1)
 angle=2*np.rad2deg(np.arccos(np.clip(abs(np.sum(unit[:-1]*unit[1:],axis=1)),0.,1.)))
 assert np.isfinite(travel).all() and np.isfinite(angle).all()
 return pos,unit,travel,angle
def stats(tr,rot,f):
 return {'frames':len(tr)+1,'distance_m':round(float(tr.sum()),5),'max_travel_m':round(float(tr.max()),6),'max_travel_at':int(f+tr.argmax()+1),'max_turn_deg':round(float(rot.max()),6),'max_turn_at':int(f+rot.argmax()+1),'max_speed_m_s':round(float(tr.max()*24),4),'max_turn_deg_s':round(float(rot.max()*24),4)}
a,b,d,e=motion(film,s.frame_start,s.frame_end)
sheet={}
for row in t['cuts']:
 f,h=row['begin'],row['finish']
 assert np.allclose(a[f-s.frame_start],row['open']['xyz'],atol=1e-5) and np.allclose(a[h-s.frame_start],row['close']['xyz'],atol=1e-5)
 cut=stats(d[f-s.frame_start:h-s.frame_start],e[f-s.frame_start:h-s.frame_start],f)
 assert cut['max_turn_deg']<2. and cut['distance_m']>.02
 sheet[row['caption']]=cut
report['film_cues']=sheet
p,q,d,e=motion(walk,w.frame_start,w.frame_end)
report['walk']=stats(d,e,w.frame_start)
assert d.max()<.074 and e.max()<5.
loc=walk.animation_data.action.fcurves.find('location',index=0)
marks=[int(k.co[0]) for k in loc.keyframe_points]
assert len(marks)==t['walk'].get('stations',1550) and marks[-1]==w.frame_end
points=marks.copy()
sel=np.array(marks)-w.frame_start
report['walk']['key_count']=len(marks)
report['walk']['path_vs_eye_m']=round(float(t['walk'].get('metres',642.27)-d.sum()),5)
table=[dict(frame=i,eye=p[j].round(6).tolist(),quaternion=q[j].round(8).tolist())for i,j in zip(points,sel)]
dump('native-keys.json',table)
def single(n):return next(a for a in s.objects if a.name.startswith(n))
prints=sorted([o for o in s.objects if 'Print frame' in o],key=lambda o:int(o.name.split()[0]))
assert len(prints)==len(t['prints'])>=300
for o,v in zip(prints,t['prints']):
 assert o.name==v['name'] and o['Print frame']==v['frame'] and abs(o['Print ratio']-v['aspect'])<.00001
 assert o['Sky']==v['sky'] and o['Tray']==v['tray']
report['presets']=len(prints)
report['fifth_edition']={'ladder_count':sum(o.name.endswith('/ Ladder to the ocean')for o in s.objects),
    'water_count':sum('/ Ripple • infinity' in o.name for o in s.objects),
    'weather_curves':len(s.world.node_tree.animation_data.action.fcurves),
    'island_primitives':len(single('Island / Beach and paths').data.polygons),
    'ocean_primitives':len(single('Water • open shelf').data.polygons)}
assert report['fifth_edition']['ladder_count']==report['fifth_edition']['water_count']==29

tray=single('146 • Floating breakfast')
from mathutils import Euler
def tray_movement(lo,hi):
 frames=range(lo,hi+1)
 loc=channels(tray,'location',3,frames)
 rot=channels(tray,'rotation_euler',3,frames)
 quat=np.array([list(Euler(r).to_quaternion()) for r in rot])
 quat=quat/np.linalg.norm(quat,axis=1)[:,None]
 tr=np.linalg.norm(np.diff(loc,axis=0),axis=1)*1000
 theta=2*np.rad2deg(np.arccos(np.clip(abs(np.sum(quat[:-1]*quat[1:],axis=1)),0.,1.)))
 assert tr.max()<3. and theta.max()<.2
 for fr in (lo-1,lo,(lo+hi)//2,hi,hi+1):
  s.frame_set(fr)
  assert all(bool(o.hide_render)==(fr in (lo-1,hi+1)) for o in tray.children)
 return {'frames':[lo,hi],'travel_max_mm':float(tr.max()),'turn_max_degrees':float(theta.max())}
c=next(v for v in t['cuts'] if v['name']=='breakfast')
report['breakfast']={'stills':tray_movement(715,947),'film':tray_movement(c['begin'],c['finish'])}
cam=single('183 Miriandhoo')
s.frame_set(int(cam['Print frame']))
x=3840;y=round(x/cam['Print ratio'])
mat=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=x,y=y)@cam.matrix_world.inverted())
def project(v):
 v=np.atleast_2d(np.array(v));hmat=np.c_[v,np.ones(len(v))]@mat.T
 return (((hmat[:,:2]/hmat[:,3,None])*[1,-1]+1.)*.5*[x,y]).round(3).tolist()
geo={'camera':cam.name,'size':[x,y],'matrix':mat.tolist(),'walk':project(p[sel]),'keyframes':marks}
geo['objects']={}
for prefix in ['146 / Quarter-sawn','Hawker / Eaves','Spa / Glass','Pearl / V trusses','Arrival / Three arches','Island Kitchen / Main pool','Otter / Cabin','Sunset Bar / Partly','146 / Infinity •']:
 o=single(prefix);mean=np.array([list(o.matrix_world@Vector(a))for a in o.bound_box]).mean(axis=0)
 geo['objects'][o.name]=project(mean)[0]
dump('projection.json',geo)
report['packed_text']=[o.name for o in bpy.data.texts]
report['states']={'film_clips':len(s.timeline_markers),'walk_markers':len(w.timeline_markers),'film_print_only_states':t.get('print_only',[])}
dump('inspection.json',report)
print(report['geometry'],report['walk'],report['breakfast'],flush=True)
