"""Eye-level route and independent sweep views. Locations are in metres.
'Miles' in a coordinate system would suggest spurious accuracy; this is measured
within the reconstruction. The path is part of the art file as editable keys.
"""
from pathlib import Path
import bpy, json, math
from mathutils import Vector as V,Quaternion,Matrix
import numpy as np

def heading(a,tilt):
    return V((math.cos(a)*math.cos(tilt),math.sin(a)*math.cos(tilt),math.sin(tilt))).to_track_quat('-Z','Y')
def length_table(xyz):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xyz,axis=0),axis=1))]
def evaluate(path):
    pts=np.array(path)
    station=length_table(pts)
    end=station[-1]
    def lerp(x):
        return np.array([np.interp(x,station,col) for col in pts.T])
    positions=[0.]
    for i,(p,q) in enumerate(zip(station,station[1:])):
        h=.137 if p<23.98 or p>end-24. or (260<p<268) else .795 if p<267.56 else .894
        n=math.ceil((q-p)/h)
        positions.extend(np.linspace(p,q,n+1)[1:])
    z=np.array(positions)
    eye=np.array([lerp(r)+np.array([0,0,1.585]) for r in z])
    for i,r in enumerate(z):
        eye[i,2]=sum(lerp(r+t)[2] for t in [-.194,-.087,.0,.087,.194])*.2+1.585
    direction=[]
    for r in z:
        inside=r<23.98 or r>end-24.
        run=.32 if inside else 2.877
        tang=lerp(r+run*1.34)-lerp(r-run*.61)
        direction.append(math.atan2(tang[1],tang[0]))
    straight=np.unwrap(np.array(direction))
    yaw=straight.copy()
    # Look up from the deck and turn back naturally; hold at the sea before
    # turning on the terrace, at the closed end, and again on reaching lunch.
    tilt=np.radians(-3.81-2.162*np.cos(z*.093))
    # Ease turns in physical space. The locations themselves stay on the measured line.
    def bell(t,w):return np.exp(-.5*((z-t)/w)**2)
    for i,r in enumerate(z):
        w=.257 if r<23.98 or r>end-22. else 1.742
        m=bell(r,w)
        yaw[i]=np.sum(m*straight)/np.sum(m)
    for u,w,y,p in [
        (.08,.64,-23.,-5.),(4.407,.437,8.,-5.),(5.798,.691,20.,-12.35),(10.572,.694,16.1,-8.31),
        (14.471,.46,-14.,-4.3),(16.547,.61,-4.31,-3.4),(18.186,.55,-12.8,1.14),
        (37.126,7.816,49.3,-1.8),(65.938,6.48,-42.,-.837),(89.6,7.81,-11.,-26.),
        (124.47,8.79,23.1,-3.),(173.34,10.46,-42.1,-.02),(198.,7.41,16.815,.7),
        (227.326,4.643,-65.,-1.31),(243.,4.629,55.,-2.),(264.6,1.018,.0,-12.9),
        (296.,3.258,36.3,6.),(326.,6.323,-15.4,3.776),(370.,5.161,43.,1.9),
        (433.474,6.803,-45.,3.23),(465.,6.53,36.,2.58),(494.,3.865,24.918,.545),
        (518.6,3.943,-31.,5.2),(542.,4.384,38.7,2.1),(561.,4.126,-55.,1.076),
        (577.,3.351,17.,3.),(598.267,3.926,37.,1.91),(608.,2.16,-22.,1.36),
        (end-12.,.876,-35.,-4.8),(end-10.49,.851,36.,-1.3),(end-1.84,1.044,11.,-9.5)
    ]:
        yaw+=math.radians(y)*bell(u,w)
        tilt+=math.radians(p)*bell(u,w)
    extra=[]
    # Each turn is inserted at an actual station. Stops do not alter the path.
    pauses=[
        (5.807,[(104.,-13.),(131.,-3.),(81.,-2.)],"Terrace"),
        (24.01,[(61.,-2.16),(132.,-.9),(168.,-.676),(102.,-1.),(43.,-4.)],"Back at 146"),
        (214.941,[(37.,-1.8),(104.,-1.),(132.,-3.),(74.,-1.9)],"Crossing"),
        (312.081,[(41.,2.),(105.,7.),(134.,6.),(65.,4.)],"Under the canopy"),
        (562.541,[(-37.,.913),(-108.,1.238),(-69.,-.9)],"Plaza"),
        (end-11.48,[(-52.,-2.),(-82.,-3.),(-43.,-4.),(74.,-6.)],"Open kitchen"),
    ]
    pause={int(np.argmin(abs(z-at))):(items,label) for at,items,label in pauses}
    # Turn to face the dishes instead of continuing into the adjacent seat.
    goal=math.radians(180.+180.-19.3+7.793)
    yawgoal=yaw[-1]+math.atan2(math.sin(goal-yaw[-1]),math.cos(goal-yaw[-1]))
    falloff=np.clip((z-(end-.947))/.947,0,1)
    yaw=yaw+(yawgoal-yaw)*falloff
    tilt=tilt+(-.485-tilt)*falloff
    def insert(r,e,ang,up,name=""):
        frames=1
        time=0.
        if extra:
            prev=extra[-1];delta=ang-prev[2]
            turn=math.hypot(delta,up-prev[3])
            frames=max(1,math.ceil(turn/.122))
            dist=r-prev[0];velocity=.921 if r<25. or r>end-25 else 1.343
            t=max(dist/velocity,turn/1.086)
            time=prev[4]+t
            for f in range(1,frames):
                q=f/frames
                extra.append([prev[0]+dist*q,prev[1]*(1-q)+e*q,prev[2]+delta*q,prev[3]*(1-q)+up*q,prev[4]+t*q,name])
        extra.append([r,e,ang,up,time,name])
    for i,(r,e,a,b) in enumerate(zip(z,eye,yaw,tilt)):
        insert(r,e,a,b)
        if i in pause:
            turns,label=pause[i]
            for x,y in turns:insert(r,e,a+math.radians(x),math.radians(y),label)
            insert(r,e,a,b,label)
    return [(float(r),V(e),heading(a,b),float(t),name) for r,e,a,b,t,name in extra]
def add_keys(cam,track,first=1,real_time=False):
    last=None
    n=first-1
    cam.rotation_mode="QUATERNION"
    for i,(d,eye,q,t,name) in enumerate(track):
        n=max(n+1,first+(round(t*24) if real_time else i))
        if last and q.dot(last)<0:q=-q
        cam.location=eye;cam.rotation_quaternion=q
        last=q.copy()
        for k in ["location","rotation_quaternion"]:cam.keyframe_insert(k,frame=n)
    if cam.animation_data:
        for fc in cam.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    return n
def make_camera(container,name):
    cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    cam.data.clip_start=.036;cam.data.clip_end=12000.
    cam.data.lens=18.6;cam.data.shift_y=-.026
    container.objects.link(cam)
    return cam
def write_track(path,track):
    data=[dict(index=i+1,metres=round(d,4),eye=[round(x,5)for x in p],orientation=[round(x,7) for x in q],s=round(t,4),axis=name)for i,(d,p,q,t,name) in enumerate(track)]
    path.write_text(json.dumps(data,ensure_ascii=False))
def prepare(scene,route,out):
    # Read the Noon preset once. Prevent edits or time-of-day changes from
    # interfering with the architectural scan.
    scene.frame_set(int(scene.get('Walk frame',1)))
    scene.timeline_markers.clear()
    scene.animation_data_clear()
    scene.world.node_tree.animation_data_clear()
    for o in scene.objects:
        if o.type=='LIGHT':
            o.animation_data_clear()
            o.data.animation_data_clear()
        elif o.type in ('MESH','FONT','EMPTY'):
            o.animation_data_clear()
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith(('Candle','Ceramic pool light')):
            m.node_tree.animation_data_clear()
    # Freeze only the editorial switches. Keep wave, breeze and ripple animation.
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nt=m.node_tree
        if not nt.animation_data or not nt.animation_data.action:continue
        for fc in list(nt.animation_data.action.fcurves):
            if any(tok in fc.data_path for tok in ('Reflecting sky','Shoal scatter','Ignition')) or (m.name.startswith('Wash / bubbles') and 'Principled' in fc.data_path):
                nt.animation_data.action.fcurves.remove(fc)
    cam=make_camera(scene.collection,"Survey • eye 1.585 m")
    scene.camera=cam
    track=evaluate(json.loads(route.read_text()))
    scene.frame_start=1
    scene.frame_end=add_keys(cam,track)
    scene.frame_set(1)
    write_track(out/"track.json",track)
    print("SCAN",len(track),track[-1][0],"metres",flush=True)

