"""Photographic edit stored as ordinary native animation in Blender 4.3."""
part('cuts')
part('cues')
def decay(t):return t*t*(3-2*t)
def ease(t,begin=0.,end=1.):
    return decay(min(1.,max(0.,(t-begin)/(end-begin))))
def diopters(u,v,f):
    return 1./((1.-f)/max(.02,u)+f/max(.02,v))
def lenspull(c,t,k):
    Dine=O('Beach table / Satay').matrix_world@T(0,0,-.004)
    p=ease(t,.019,.941)
    along=.238*t+.762*p
    # Acceleration precedes the gaze. Pull halfway through the look and
    # rest on the bowl, leaving a quiet beat at the end of the move.
    a=V((.713,.464,.246)).lerp(V((.739,.253,.327)),along)
    b=V((.157,.254,.093)).lerp(V((-.184,.012,.109)),ease(t,.113,.819))
    a.z+=.0057*sin(pi*t)
    p=Dine@a
    view=(Dine@b-p).normalized()
    q=view.to_track_quat('-Z','Y')@Quaternion((0,0,1),.0023*sin(3.7*t))
    f=ease(t,.311,.71)
    near=(Dine@V((.185,.282,.086))-p).dot(view)
    far=(Dine@V((-.249,.022,.085))-p).dot(view)
    return p,q,diopters(near,far,f)
def sight(c,t,k):
    # Both positions share the same ground station. This is a head tilt
    # towards the crown, not a crop from the original portrait lens.
    a,b=[shot(n).matrix_world.copy() for n in (289,288)]
    mix=ease(t,.207,.643)
    p=a.translation.copy()+a.to_quaternion()@V((.059*(t-.45),.031*mix,-.022*t))
    q=a.to_quaternion().slerp(b.to_quaternion(),mix)
    q=Quaternion((0,0,1),radians(1.8-5.34*ease(t,.539,.865)))@q
    q=q@Quaternion((1,0,0),radians(-1.741*ease(t,.75,1.)))
    q=q@Quaternion((0,0,1),radians(.378*sin(t*5.312)))
    return p,q,9.4-1.66*mix
def composition(c,t,k,refpose,lens):
    name=c['name']
    if name=='table':return lenspull(c,t,k)
    if name=='look':return sight(c,t,k)
    delta=t-.5
    u=.443*t+.557*decay(t)-.5
    radio=(k-c['centre'])/24.
    # The curtains, the lip and the timber planks give a parallax cue.
    pos=refpose.translation.copy()
    q0=refpose.to_quaternion()
    pivot=pos+q0@V((0.,0.,-c['pivot']))
    locked=lens.dof.focus_distance if lens.dof.use_dof else c['pivot']
    if name in ('weather','inside','wake','blue'):locked={'weather':6.81,'inside':9.64,'wake':8.47,'blue':8.81}[name]
    focalpt=pos+q0@V((0,0,-locked))
    right,forward,lift=c['travel']
    moving=name in ('walk','bridge','arrival','return','out')
    if moving:
        # Damp the vertical step strongly; the house itself never moves.
        u=.931*t+.069*decay(t)-.5
    hold=name in ('weather','wake','inside','ladder','blue','candle')
    if name=='blue':u=ease(t,.0,.826)-.5
    sway=.0;rise=.0;roll=0.
    if moving:
        phase=(radio*1.693+.073)*pi
        sway=.0114*sin(phase+.37)
        rise=.0076*sin(2*phase-.5)
        roll=.1024*sin(phase-.71)
    elif hold:
        phase=radio*1.927+1.523
        sway=.00191*sin(phase+.21);rise=.0022*cos(phase*.819)
        roll=.031*sin(phase)
    p=pos+q0@V((right*u+sway,.0,-forward*u))+V((0,0,lift*u+rise))
    delta_q=(pivot-pos).normalized().rotation_difference((pivot-p).normalized())
    q=Quaternion((0,0,1),radians(c['pan']*u))@Quaternion().slerp(delta_q,c['lock'])@q0
    q=q@Quaternion((1,0,0),radians(u*c['tilt']))@Quaternion((0,0,1),radians(u*c['roll']+roll))
    f=(focalpt-p).dot(q@V((0,0,-1)))
    if name=='wake':f=diopters(1.058,f,ease(t,.107,.689))
    if name=='turn':f=diopters(3.064,f,ease(t,.016,.624))
    if name=='ladder':f=diopters(1.412,4.82,ease(t,.28,.796))
    if name=='rail':f=diopters(1.712,1.994,ease(t,.133,.807))
    if name=='blue':f=diopters(f,1.315,ease(t,.51,.984))
    return p,q,f
def edit_camera():
    use('V  /  The film')
    d=D.cameras.new('36 mm • between two tides')
    d.sensor_width=36.
    d.sensor_fit='AUTO';d.clip_start=.014;d.clip_end=12000.
    d.dof.use_dof=True;d.dof.aperture_blades=9
    d.dof.aperture_rotation=.067
    d.show_passepartout=True;d.passepartout_alpha=1.
    cam=obj('When the wind rose • 24 fps',d)
    cam.rotation_mode='QUATERNION'
    bpy.context.view_layer.update()
    s.timeline_markers.clear()
    for c in cuts:
        ref=shot(c['camera'])
        a0=ref.matrix_world.copy();d0=ref.data
        d.lens=d0.lens if c['name']!='look' else 24.6
        d.shift_x=d0.shift_x;d.shift_y=d0.shift_y
        d.dof.aperture_fstop=c['stop']
        if c['name']=='wake':d.dof.aperture_fstop=4.51
        c['focal_length_mm']=round(d.lens,4)
        for channel in ['lens','shift_x','shift_y','dof.aperture_fstop']:
            d.keyframe_insert(channel,frame=c['begin'])
        s.timeline_markers.new(c['caption'],frame=c['begin'])
        prev=None
        for k in range(c['begin'],c['finish']+1):
            t=(k-c['begin'])/(c['finish']-c['begin'])
            p,q,focus=composition(c,t,k,a0,d0)
            if prev is not None and prev.dot(q)<0:q=-q
            q.normalize()
            cam.location=p;cam.rotation_quaternion=q
            assert focus>.065,(c['name'],focus)
            d.dof.focus_distance=focus
            for path in ('location','rotation_quaternion'):cam.keyframe_insert(path,frame=k)
            d.keyframe_insert('dof.focus_distance',frame=k)
            prev=q
            if k in (c['begin'],c['event'],c['finish']):
                tag='open' if k==c['begin'] else 'close' if k==c['finish'] else 'gaze'
                c[tag]=dict(xyz=list(p),quaternion=list(q),focus=round(focus,6))
    boundaries=set(c['finish'] for c in cuts)
    for host in (cam,d):
        for ch in host.animation_data.action.fcurves:
            step=ch.data_path not in ('location','rotation_quaternion','dof.focus_distance')
            for k in ch.keyframe_points:
                k.interpolation='CONSTANT' if step or round(k.co.x) in boundaries else 'LINEAR'
            ch.update()
    return cam
def commit_shoot():
    # One island, a dedicated sequence, an insert library, one real-time walk.
    global stills
    stills=s.copy()
    stills.name='Stills · 146 and the island'
    if stills.animation_data.action==s.animation_data.action:
        stills.animation_data.action=s.animation_data.action.copy()
    stills.camera=shot(74)
    stills.frame_end=2501;stills.frame_set(986)
    # An inactive scene may retain another scene's original view transform.
    # Give the stored library its correct starting EV before the first switch.
    ev=stills.animation_data.action.fcurves.find('view_settings.exposure')
    stills.view_settings.exposure=ev.evaluate(stills.frame_current)
    assert abs(stills.view_settings.exposure+.95)<.0001
    stills.timeline_markers.clear()
    for n,label in [(49,'Dawn'),(436,'Room'),(761,'Breakfast'),(986,'Squall'),(1146,'Jetty'),(1287,'Shade'),(1600,'Wok'),(1668,'Lunch'),(2029,'Sunset'),(2113,'Blue'),(2155,'Breakfast / sea')]:
        stills.timeline_markers.new(label,frame=n)
    stills['Home frame']=986
    stills['Edit']='Select a numbered camera and the frame on the camera card. The strip here holds lighting states and short actions.'
    s.name='Film · 起风的时候'
    s.camera=edit_camera()
    s['Home frame']=byname['turn']['centre']
    s.frame_end=LAST;s.frame_start=FIRST
    s.frame_preview_end=LAST;s.frame_preview_start=FIRST;s.use_preview_range=False
    s.render.fps=24;s.render.fps_base=1.;s.frame_step=1
    s.render.use_motion_blur=False;s.render.use_sequencer=False
    s.render.filepath='//renders/#####'
    s['Edition']=5
    s['Timeline']='21 cuts at 24 fps. The scene starts at 16001 to keep the still states and the continuous walk independent.'
    s.frame_set(s['Home frame']);bpy.context.view_layer.update()
    for sc in (s,stills,walk):
        sc.render.resolution_x=3840;sc.render.resolution_y=2160
        sc.render.resolution_percentage=100
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
        sc.render.image_settings.color_mode='RGB'
        sc.render.use_file_extension=True;sc.render.use_overwrite=False
        sc.render.use_persistent_data=True
        sc.render.use_motion_blur=False
        sc.cycles.seed=231223;sc.cycles.use_animated_seed=False
        sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_min_samples=16
        sc.cycles.adaptive_threshold=.011;sc.cycles.samples=128
    stills.render.filepath='//stills/####'
    walk.render.filepath='//walk/#####'
    assert bpy.context.scene==s
    print('INFO edited scene',s.name,s.camera.name,'frames',FIRST,LAST,'library',stills.name,flush=True)
    prints=[]
    for o in sorted([o for o in s.objects if o.type=='CAMERA' and 'Print frame' in o],key=lambda o:int(o.name.split()[0])):
        prints.append(dict(name=o.name,frame=int(o['Print frame']),aspect=float(o['Print ratio']),sky=o['Sky'],tray=o['Tray'],lens=o.data.lens))
    notes=dict(edition=5,version=bpy.app.version_string,film_scene=s.name,frame_start=FIRST,frame_end=LAST,fps=24,length=LAST-FIRST+1,
        duration=(LAST-FIRST+1)/24,home=s['Home frame'],film_camera=s.camera.name,library=stills.name,
        walk=dict(scene=walk.name,start=walk.frame_start,end=walk.frame_end,camera=walk.camera.name,stops=[(k.name,k.frame) for k in walk.timeline_markers]),
        cuts=cuts,prints=prints)
    route=np.array(json.loads((ROOT/'calibration/path.json').read_text()))
    notes['walk']['metres']=float(np.linalg.norm(np.diff(route,axis=0),axis=1).sum())
    notes['walk']['stations']=len(walk.camera.animation_data.action.fcurves.find('location',index=0).keyframe_points)
    notes['print_only']=sorted(set(item['frame'] for item in prints))
    folder=ROOT/'calibration' if a.save and 'final' in a.save.resolve().parts else WORK
    (folder/'timeline.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2)+'\n')
commit_shoot()
