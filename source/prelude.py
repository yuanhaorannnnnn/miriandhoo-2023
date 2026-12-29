"""Local construction and shader utilities, in metres. Blender 4.3.0."""
from pathlib import Path
from math import *
import bpy
from mathutils import Vector as Vec,Matrix,Quaternion,Euler
import bpy,os,sys,json,random,time,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
WORK=ROOT/'.work'
BASE=WORK/'island.blend'
D=bpy.data
V=Vec
I=Matrix.Identity(4)
def T(x=0,y=0,z=0,a=0):return Matrix.Translation((x,y,z)) @ Matrix.Rotation(a,4,'Z')
def R(a,axis='X'):return Matrix.Rotation(a,4,axis)
def hexc(c):
    if type(c)==str:
        def lin(k):
            v=k/255.
            return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
        return (*map(lin,bytes.fromhex(c.strip('#'))),1)
    if isinstance(c,(float,int)):return (c,c,c,1)
    return (*c,1) if len(c)==3 else tuple(c)
color=hexc
def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def lerp(a,b,f):return (1-f)*a+f*b
def first(it,kind):return next(n for n in it if n.type==kind)
def objname(p):return next(o for o in D.objects if o.name.startswith(p))
def O(p):return D.objects.get(p) or objname(p)
def M(p):return D.materials[p]
def shot(n):
    tag=str(int(n)).zfill(2)
    return next(o for o in D.objects if o.type=='CAMERA' and o.name.startswith(tag+' '))
def load(src=BASE,ui=True):
    if src==BASE:
        with open(src,'rb') as f:
            expected=json.loads(src.with_suffix('.json').read_text())['master']
            assert hashlib.file_digest(f,'sha256').hexdigest()==expected
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=ui,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    global s,walk,H,N,H0
    s=bpy.context.scene
    walk=next(b for b in D.scenes if b.name.startswith('Walk'))
    H=O("146 / Ripple").matrix_world.copy()
    N=O('Island / Beach and paths').matrix_world.copy()
    H0=H.copy();H0.translation.z=0
    print('LOADED',src,s.name,s.frame_current,flush=True)
def collection(title):
    c=D.collections.get(title) or D.collections.new(title)
    for scene in (s,walk):
        if c.name not in scene.collection.children:scene.collection.children.link(c)
    return c
def use(col):
    global coll
    coll=collection(col) if type(col)==str else col
def obj(n,d,col=None):
    a=D.objects.new(n,d)
    (col if col is not None else coll).objects.link(a);return a
def drop(o):
    data=o.data;D.objects.remove(o,do_unlink=True)
    if data.users==0 and isinstance(data,bpy.types.Mesh):D.meshes.remove(data)
def replace_mesh(o,mesh):
    previous=o.data;o.data=mesh
    if previous.users==0:D.meshes.remove(previous)
def rectmesh(n,x,y,z,m,sm=True):
    ny,nx=z.shape
    p=np.stack(np.broadcast_arrays(x,y,z),-1)
    r=np.arange(nx*ny,dtype='i').reshape(ny,nx)
    polys=np.stack((r[:-1,:-1],r[:-1,1:],r[1:,1:],r[1:,:-1]),-1)
    return polymesh(n,p,polys,m,sm)
def polymesh(n,p,polys,m,sm=True,indices=None):
    me=D.meshes.new(n)
    pts=p.reshape(-1,3)
    me.vertices.add(len(pts));me.vertices.foreach_set('co',np.asarray(pts,dtype='f').ravel())
    ind=polys.shape[-1];q=polys.size//ind
    me.loops.add(polys.size);me.loops.foreach_set('vertex_index',np.asarray(polys,dtype='i').ravel())
    me.polygons.add(q);me.polygons.foreach_set('loop_start',np.arange(0,polys.size,ind,dtype='i'))
    if sm:me.polygons.foreach_set('use_smooth',np.ones(q,dtype=np.bool_))
    for mat in (m if isinstance(m,(list,tuple)) else [m]):me.materials.append(mat)
    if indices is not None:me.polygons.foreach_set('material_index',np.asarray(indices,'i').ravel())
    me.update(calc_edges=True)
    return me
def verts_of(me):
    v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel());return v
def attr(me,key,values,kind='FLOAT'):
    a=me.attributes.get(key) or me.attributes.new(key,kind,'POINT')
    a.data.foreach_set({'FLOAT':'value','FLOAT_COLOR':'color','FLOAT_VECTOR':'vector'}[kind],np.array(values,'f').ravel());return a
def usemat(o,original,new):
    for slot in o.material_slots:
        if slot.material and slot.material.name==original:
            slot.link='OBJECT';slot.material=new
def linear(id,cycle=False,filter_=None,constant=False):
    if not id.animation_data or not id.animation_data.action:return
    for f in id.animation_data.action.fcurves:
        if filter_ and filter_ not in f.data_path:continue
        for p in f.keyframe_points:p.interpolation='CONSTANT' if constant else 'LINEAR'
        f.extrapolation='CONSTANT' if constant else 'LINEAR'
        if cycle and not f.modifiers:f.modifiers.new('CYCLES')
        f.update()
def clock_value(socket,initial=0.,rate=1.,at=1):
    # Seconds rather than frames. Linear extrapolation also drives the Walk scene.
    for fr in (at,at+24):
        socket.default_value=initial+rate*((fr-at)/24)
        socket.keyframe_insert('default_value',frame=fr)
    linear(socket.id_data,filter_=socket.path_from_id('default_value'))
    return socket
def keyed(socket,keys,constant=True):
    for fr,val in keys:
        socket.default_value=val;socket.keyframe_insert('default_value',frame=fr)
    linear(socket.id_data,filter_=socket.path_from_id('default_value'),constant=constant)
    return socket
def basic(title,c='ffffff',rough=.52,metal=0,**kw):
    m=D.materials.new(title)
    m.diffuse_color=hexc(c);m.use_nodes=True
    p=bsdf(m)
    p.inputs['Base Color'].default_value=hexc(c)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    for k,v in kw.items():p.inputs[k.replace('_',' ')].default_value=v
    return m
def bsdf(m):return first(m.node_tree.nodes,'BSDF_PRINCIPLED')
def src(socket):return socket.links[0].from_socket if socket.is_linked else socket.default_value
def unplug(socket):
    for l in tuple(socket.links):socket.id_data.links.remove(l)
def setval(socket,v):
    if isinstance(v,bpy.types.NodeSocket):
        if v==socket:return
        socket.id_data.links.new(v,socket);return
    unplug(socket)
    if socket.type=='RGBA':v=hexc(v)
    socket.default_value=v
def wire(nd,i,v):setval(nd.inputs[i],v)
class Net:
    # Grow the graph left to right. Optional explicit rack location per block.
    def __init__(self,target,x=-3800,y=-1000,rows=7,step=263):
        self.nt=target.node_tree if hasattr(target,'node_tree') else target
        self.nodes=self.nt.nodes;self.start(x,y,rows);self.step=step
    def start(self,x,y,rows=7):self.x=x;self.y=y;self.rows=rows;self.i=0;return self
    def new(self,kind,name=None,xy=None,**attr):
        n=self.nodes.new('ShaderNode'+kind)
        if xy is None:
            xy=(self.x+self.i//self.rows*self.step,self.y-self.i%self.rows*408);self.i+=1
        n.location=xy
        if name:n.label=n.name=name
        for k,v in attr.items():setattr(n,k,v)
        return n
    def math(self,op,*args,name=None,clamp=False):
        n=self.new('Math',name,operation=op,use_clamp=clamp)
        for i,a in enumerate(args):wire(n,i,a)
        return n.outputs[0]
    def mul(self,a,b,**kw):return self.math('MULTIPLY',a,b,**kw)
    def add(self,a,b,**kw):return self.math('ADD',a,b,**kw)
    def sub(self,a,b,**kw):return self.math('SUBTRACT',a,b,**kw)
    def mad(self,a,b,c,**kw):return self.math('MULTIPLY_ADD',a,b,c,**kw)
    def vm(self,op,*args,name=None):
        n=self.new('VectorMath',name,operation=op)
        for i,a in enumerate(args):wire(n,3 if op=='SCALE' and i==1 else i,a)
        return n.outputs[1 if op in ('DOT_PRODUCT','DISTANCE','LENGTH') else 0]
    def vs(self,v,k,**kw):return self.vm('SCALE',v,k,**kw)
    def va(self,a,b,**kw):return self.vm('ADD',a,b,**kw)
    def vx(self,a,b,**kw):return self.vm('MULTIPLY',a,b,**kw)
    def vd(self,a,b,**kw):return self.vm('DOT_PRODUCT',a,b,**kw)
    def split(self,v):
        n=self.new('SeparateXYZ');wire(n,0,v);return tuple(n.outputs)
    def xyz(self,x,y,z):
        n=self.new('CombineXYZ')
        for j,v in enumerate((x,y,z)):wire(n,j,v)
        return n.outputs[0]
    def mix(self,a,b,f=1.,mode='MIX',name=None):
        n=self.new('MixRGB',name,blend_type=mode)
        for i,v in enumerate((f,a,b)):wire(n,i,v)
        return n.outputs[0]
    def ramp(self,s,points,name=None,mode='LINEAR'):
        n=self.new('ValToRGB',name)
        n.color_ramp.interpolation=mode
        el=n.color_ramp.elements
        el[0].position=0.;el[1].position=1.
        for i,(t,v) in enumerate(points):
            e=el[0] if i==0 else el[-1] if i==len(points)-1 else el.new(t)
            e.position=t;e.color=hexc(v)
        wire(n,0,s)
        return n.outputs[0]
    def map(self,s,a,b,u=0,v=1,interp='SMOOTHERSTEP',name=None,clamp=True):
        n=self.new('MapRange',name,interpolation_type=interp,clamp=clamp)
        for i,k in enumerate([s,a,b,u,v]):wire(n,i,k)
        return n.outputs[0]
    def attr(self,attr,output='Fac'):
        return self.new('Attribute',attribute_name=attr).outputs[output]
    def tc(self,space='Object'):return self.new('TexCoord').outputs[space]
    def coord(self,space='Position'):return self.new('NewGeometry').outputs[space]
    def noise(self,uv,scale=1.,detail=3.3,rough=.54,dist=0.,name=None,w=None):
        n=self.new('TexNoise',name,noise_dimensions='3D' if w is None else '4D')
        for k,v in [('Vector',uv),('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)]:wire(n,k,v)
        if w is not None:wire(n,'W',w)
        return n.outputs[0]
    def tex(self,im,uv,name=None,interp='Linear'):
        t=self.new('TexImage',name,image=im,interpolation=interp)
        wire(t,0,uv);return t.outputs[0]
    def bump(self,h,dist=.001,strength=.6,norm=None,name=None):
        n=self.new('Bump',name)
        for key,v in [('Strength',strength),('Distance',dist),('Height',h)]:wire(n,key,v)
        if norm is not None:wire(n,'Normal',norm)
        return n.outputs[0]
    def shad(self,a,b,f,name=None):
        n=self.new("MixShader",name)
        for i,k in enumerate((f,a,b)):wire(n,i,k)
        return n.outputs[0]
    def elapsed(self,name='Time in seconds',start=0.,rate=1.):return clock_value(self.new('Value',name).outputs[0],start,rate)
def pack(path,colorspace='Non-Color',label=None):
    im=D.images.load(str(path))
    im.colorspace_settings.name=colorspace
    im.pack()
    im.filepath_raw='//'+path.name
    if label:im.name=label
    return im
def preview(camnum,B,p,q,lens=38,ref=74,focus=None,fstop=9):
    d=D.cameras.new(camnum);o=obj(camnum,d)
    loc=B@V(p);dst=B@V(q)
    o.location=loc;o.rotation_euler=(dst-loc).to_track_quat('-Z','Y').to_euler()
    d.lens=lens;d.clip_start=.015;d.clip_end=12000;d.sensor_width=36
    if focus is not False:
        d.dof.use_dof=True;d.dof.focus_distance=focus or (dst-loc).length;d.dof.aperture_fstop=fstop;d.dof.aperture_blades=9
    for k in ('Sky','Tray','Print frame'):o[k]=shot(ref)[k]
    o['Print ratio']=16/9
    return o
def start(X=I):
    global xf, verts, faces, ids, mats, smooth
    xf = X
    verts = []
    faces = []
    ids = []
    mats = []
    smooth = []


def add(v, f, m, sm=False):
    if m not in mats:
        mats.append(m)
    off = len(verts)
    verts.extend(v)
    faces.extend([tuple(j + off for j in a) for a in f])
    ids.extend([mats.index(m)] * len(f))
    smooth.extend([sm] * len(f))


def finish(name, bev=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(ids, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.array(smooth, dtype=np.bool_))
    me.update()
    o = obj(name, me)
    o.matrix_world = xf
    if bev:
        b = o.modifiers.new("Soft edge", "BEVEL")
        b.width = bev
        b.segments = 3
        b.harden_normals = True
        b.use_clamp_overlap = True
        b.limit_method = "ANGLE"
        b.angle_limit = 0.71
    return o


def box(p, size, m, A=I):
    x, y, z = p
    u, v, w = (t / 2 for t in size)
    a = [(x + i, y + j, z + k) for k in (-w, w) for i, j in [(-u, -v), (u, -v), (u, v), (-u, v)]]
    add(
        a if A is I else [A @ V(t) for t in a],
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
    )


def grid(rows, m, sm=True, loop=False, rev=False):
    n = len(rows[0])
    f = []
    for j in range(len(rows) - 1):
        for i in range(n if loop else n - 1):
            a = j * n + i
            b = j * n + (i + 1) % n
            f.append((a, b, b + n, a + n)[:: -1 if rev else 1])
    add([p for r in rows for p in r], f, m, sm)


def lathe(p, profile, m, n=24, A=I, sy=1):
    h = A @ T(*p)
    grid(
        [
            [h @ V((r * cos(t * tau / n), sy * r * sin(t * tau / n), z)) for t in range(n)]
            for r, z in profile
        ],
        m,
        True,
        True,
    )


def cyl(p, r, h, m, n=20, A=I, sy=1):
    lathe(p, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], m, n, A, sy)


def rod(a, b, r, m, n=10, A=I, r2=None):
    a = V(a)
    b = V(b)
    d = b - a
    if d.length < 1e-6:
        return
    h = A @ T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    lathe((0, 0, 0), [(0, 0), (r, 0), (r2 or r, d.length), (0, d.length)], m, n, h)


def beam(a, b, w, h, m, A=I):
    d = V(b) - V(a)
    box(
        (0, 0, d.length / 2),
        (w, h, d.length),
        m,
        A @ T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(),
    )


def line(points, r, m, A=I, n=8):
    for a, b in zip(points, points[1:]):
        rod(a, b, r, m, n, A)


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
