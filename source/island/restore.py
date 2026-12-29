"""Miriandhoo: reference-matched revision. Run from project root with bpy 4.3."""
from pathlib import Path
import os,sys,json,math,bpy,time
import numpy as np
here=Path(__file__).resolve().parent
base=here.parent
project=base.parent
os.chdir(project)
def part(filename):
 path=here/(filename+'.py')
 exec(compile(path.read_text(),str(path),'exec'),globals())
part('core')
K=loc(326,305,1.966,pi)
P=loc(379,309,1.835,pi)
args=sys.argv[1:]
scratch=Path(os.environ.get('D',str(base/'studies')))
def openfile():
 global s
 bpy.ops.wm.open_mainfile(filepath=str(project/'master/Miriandhoo.blend'),load_ui=False,use_scripts=False)
 s=device();s.frame_set(1)
 s.render.resolution_percentage=100
 s.cycles.use_auto_tile=False
 s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
 s.render.use_persistent_data=True
 s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGB'
 s.render.image_settings.color_depth='8'
 s.render.image_settings.compression=18
 s.cycles.use_denoising=True
 s.cycles.diffuse_bounces=5
 s.cycles.glossy_bounces=4
 s.cycles.samples=64
 s.cycles.max_bounces=11
 s.cycles.sample_clamp_indirect=9
 s.render.filepath='//frames/'
 bpy.context.preferences.filepaths.save_version=0
openfile()
def oldgroup(tag):
 return next(c for c in bpy.data.collections if c.name.startswith(tag+'   /'))
def rm(o):
 bpy.data.objects.remove(o,do_unlink=True)
def remove(tag,parts=None,keep=()):
 for o in list(oldgroup(tag).objects):
  if o.type=='CAMERA' or o.name.startswith(keep):continue
  if parts is None or o.name.startswith(parts):rm(o)
def oldmat(tag):
 return next(m for m in bpy.data.materials if m.name.startswith(tag))
def smooth_obj(o,sub=1,solid=0):
 if sub:
  md=o.modifiers.new('Continuous surface','SUBSURF');md.levels=1;md.render_levels=sub
 if solid:
  md=o.modifiers.new('Woven fold','SOLIDIFY');md.thickness=solid;md.offset=-1
 return o
def pipe(pts,r,m,B=I,n=9,loop=False):
 pts=[V(p) for p in pts]
 if loop and (pts[0]-pts[-1]).length<1e-5:pts.pop()
 v0=None;rows=[];cnt=len(pts)
 for i,p in enumerate(pts):
  u=pts[(i+1)%cnt if loop else min(cnt-1,i+1)]-pts[(i-1)%cnt if loop else max(i-1,0)]
  u.normalize()
  if u.length<1e-6:continue
  if v0 is None or abs(v0.dot(u))>.96:v0=u.orthogonal().normalized()
  b=u.cross(v0).normalized();v0=b.cross(u).normalized()
  rows.append([B@(p+r*(v0*cos(tau*k/n)+b*sin(tau*k/n))) for k in range(n)])
 if loop:rows.append(rows[0])
 if len(rows)>1:grid(rows,m,True,True)
def spline(pts,n=8,closed=False):
 ps=list(map(V,pts));length=len(ps);result=[]
 for i in range(length if closed else length-1):
  a,b,c,d=[ps[j%length if closed else max(0,min(length-1,j))] for j in [i-1,i,i+1,i+2]]
  for j in range(n):
   t=j/n
   result.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))))
 if not closed:result.append(ps[-1])
 return result
def fillet(B,p,dim,r,m,n=6):
 # oblong cushion with rolled top and bottom edges in local xy
 w,d,h=(a/2 for a in dim);r=min(w*.98,d*.98,h*.997,r)
 C=B@T(*p)
 rows=[]
 for a in [*np.linspace(-pi/2,0,n),*np.linspace(0,pi/2,n)]:
  rr=r*cos(a);z=(h-r)*(-1 if len(rows)<n else 1)+r*sin(a)
  row=[]
  for i,(x,y) in enumerate([(w-r,d-r),(r-w,d-r),(r-w,r-d),(w-r,r-d)]):
   for j in range(n):
    t=(i+j/(n-1))*pi/2
    row.append(C@V((x+max(.00001,rr)*cos(t),y+max(.00001,rr)*sin(t),z)))
  rows.append(row)
 grid(rows,m,True,True)
 for row,up in [(rows[0],False),(rows[-1],True)]:
  add(row,[tuple(range(len(row)))[::1 if up else -1]],m)
def perimeter(w,d,r,z,n=9):
 return [(x+r*cos((i+j/n)*pi/2),y+r*sin((i+j/n)*pi/2),z) for i,(x,y) in enumerate([(w/2-r,d/2-r),(r-w/2,d/2-r),(r-w/2,r-d/2),(w/2-r,r-d/2)]) for j in range(n+1)]
def ring(p,w,d,r,z,radius,m,B=I):
 pipe(perimeter(w,d,r,z),radius,m,B@T(*p),10,True)
def still(name,X,p,q,lens=25,shift=(0,0),dof=None):
 o=camera(name,X,p,q,lens)
 o.data.shift_x,o.data.shift_y=shift
 if dof:
  o.data.dof.use_dof=True;o.data.dof.focus_distance=dof[0];o.data.dof.aperture_fstop=dof[1];o.data.dof.aperture_blades=9
 return o
def rotor(o,x,y,period):
 B=o.matrix_world.copy()
 o.data.transform(T(-x,-y,0))
 o.matrix_world=B@T(x,y,0)
 yaw=o.rotation_euler.z
 for f in (1,1+period):
  o.rotation_euler.z=yaw+(f-1)*tau/period
  o.keyframe_insert("rotation_euler",index=2,frame=f)
 fc=o.animation_data.action.fcurves[0]
 for key in fc.keyframe_points:key.interpolation="LINEAR"
 fc.extrapolation="LINEAR";fc.update()
 o.rotation_euler.z=yaw
def render(index):
 width=int(os.environ.get("PX",1040))
 samples=int(os.environ.get('SPP',16))
 aspect=float(os.environ.get('ASPECT',0))
 dest=Path(os.environ.get('DEST',str(scratch)));dest.mkdir(exist_ok=True,parents=True)
 s.cycles.samples=samples
 s.render.resolution_x=width
 for name in index:
  o=next(o for o in s.objects if o.type=='CAMERA' and o.name.split()[0]==name)
  if "Print frame" in o: s.frame_set(int(o["Print frame"]))
  elif "for_still" in globals():for_still(name)
  s.camera=o
  aspect0=aspect or ratios.get(name,1.7777777778)
  s.render.resolution_y=round(width/aspect0)
  s.render.filepath=str(dest.absolute()/(os.environ.get('TAG','shot')+'-'+name+'.png'))
  bpy.ops.render.render(write_still=True)
def save():
 saved_options=[(sc,sc.cycles.device,sc.cycles.denoising_use_gpu) for sc in bpy.data.scenes]
 for sc,_,_ in saved_options:sc.cycles.device='CPU';sc.cycles.denoising_use_gpu=False
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.clip_end=14500;v.overlay.show_overlays=False;v.shading.type='SOLID';v.region_3d.view_camera_zoom=12.;v.region_3d.view_perspective='CAMERA';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ.get('SAVE',str(base/'Miriandhoo.blend'))).resolve()),compress=True)
 for sc,dev,den in saved_options:sc.cycles.device=dev;sc.cycles.denoising_use_gpu=den
ratios={'31':1096/772,'32':1.5,'33':3290/1524,'34':3286/1679,'35':1.5,'36':1.5}
group("Lenses • matched views")
still("31 Facing lounge",H,(5.493,4.371,1.331),(-6.3,4.371,1.331),21.57,(-.059,.020))
still("32 Dining from lounge",H,(-5.464,4.284,1.35),(7.55,4.284,1.35),20.7,(.042,-.029))
still("33 Glass floor",H,(-7.491,3.026,1.297),(-2.13,7.659,1.297),15.5,(0,-.082))
still("34 Hawker",K,(-10.999,11.573,1.198),(-2.988,5.587,1.198),41.744,(0,-.0163))
still("35 Whitework",H,(3.739,5.58,1.29),(1.534,3.316,.828),43,(0,0),(2.94,5))
still("36 From the deck",H,(2.843,8.43,1.5),(-.723,3.6,1.5),26,(0,-.055))
if 'before' not in args:
 part('relocate')
 part('materials')
 part('villa')
 for module in ['tide','grain','deck','workshop','hawker','lived','fittings','jetties','public','shore','surf','under_glass','daylight','memories','beachfront','village','passage','grove','seaward','wrack','searim','breakfast','lunch','weather','evening','outlook','after_sun','prune','portrait','views','grade','breeze','lens']:
  if module=='lens' and 'untimed' in args:continue
  part(module)
if 'save' in args:save()
render([x for x in args if x.isnumeric()])
