"""The master edit, exposure cues, preset camera registry and a real-time
reference walk. All motion uses ordinary Blender keys; no file-open script,
runtime package, driver, linked project or external cache is required.
"""
from mathutils import Quaternion
from scan import make_camera, evaluate, add_keys

part("edit")
s.name="Miriandhoo · December 2023"
s.timeline_markers.clear()
s.render.fps=24;s.render.fps_base=1.0
s.render.resolution_x=3840;s.render.resolution_y=2160
s.render.resolution_percentage=100
s.render.use_motion_blur=False
s.render.motion_blur_shutter=.277
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='8'
s.render.filepath='//frames/'
s.cycles.samples=128
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_min_samples=16
s.cycles.adaptive_threshold=.009
s.cycles.seed=231223
s.cycles.use_animated_seed=False
s.cycles.use_denoising=True
s.cycles.denoiser="OPENIMAGEDENOISE"
s.cycles.denoising_prefilter='ACCURATE'
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.preview_samples=20
s.cycles.use_preview_denoising=True
s.cycles.max_bounces=11
s.cycles.diffuse_bounces=5
s.cycles.glossy_bounces=5
s.cycles.transparent_max_bounces=17
s.cycles.transmission_bounces=10
s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS'
s.frame_start=1
s.frame_end=sum(c[1] for c in edit)
film=s.camera
film.animation_data_clear();film.data.animation_data_clear()
film.name="December • moving camera"
film.data.name="December • 36 mm gate"
film.rotation_mode='QUATERNION'
film.data.lens_unit='MILLIMETERS'
film.data.sensor_width=36.;film.data.sensor_fit='AUTO'
film.data.clip_start=.025;film.data.clip_end=14000.
film.data.dof.use_dof=True;film.data.dof.aperture_blades=9
film.data.dof.focus_object=None
for camera_data in bpy.data.cameras:
    camera_data.show_passepartout=True
    camera_data.passepartout_alpha=1.
bpy.context.view_layer.update()
# Use continuous currents rather than easing every UV channel into a stop.
def curve_interpolation(host,style='LINEAR',extrapolate=False):
    if not host.animation_data or not host.animation_data.action:return
    for fc in host.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.interpolation=style
        if extrapolate:fc.extrapolation='LINEAR'
        fc.update()
for mat0 in bpy.data.materials:
    if mat0.use_nodes:curve_interpolation(mat0.node_tree,'LINEAR',True)
for sl in bpy.data.shape_keys:
    if not sl.animation_data or not sl.animation_data.action:continue
    for fc in sl.animation_data.action.fcurves:
        if not fc.modifiers and len(fc.keyframe_points)>40:
            fc.modifiers.new("CYCLES")
def camera_keys(cue,first):
    idx,duration,right,forward,lift,depth,lock,pan,tilt,sound=cue
    last=first+duration-1
    anchor=cam_by_id(idx)
    mat0=anchor.matrix_world.copy();p0=mat0.translation.copy()
    q0=mat0.to_quaternion()
    pivot=p0+q0@V((0.,0.,-depth))
    f=anchor.data
    lens0=f.lens
    dof0=f.dof.focus_distance if f.dof.use_dof else depth
    aperture=f.dof.aperture_fstop if f.dof.use_dof else (10. if depth<100 else 8.31)
    focus=p0+q0@V((0,0,-dof0))
    film.data.lens=lens0
    film.data.shift_x=f.shift_x
    film.data.shift_y=f.shift_y
    film.data.dof.aperture_fstop=aperture
    for channel in ['lens','shift_x','shift_y','dof.aperture_fstop']:
        film.data.keyframe_insert(channel,frame=first)
    eye0=None;eye1=None;oldq=None
    for k in range(duration):
        t=k/(duration-1)
        # Ease without stopping on every cut. The middle pose is the still camera.
        a=.68*t+.32*(3*t*t-2*t**3)-.5
        pos=p0+q0@V((right*a,0,-forward*a))+V((0,0,lift*a))
        newq=(pivot-pos).to_track_quat('-Z','Y')
        orient=q0.slerp(newq,lock)
        orient=Quaternion((0,0,1),radians(a*pan))@orient@Quaternion((1,0,0),radians(a*tilt))
        if oldq is not None and oldq.dot(orient)<0:orient=-orient
        oldq=orient.copy()
        film.location=pos
        film.rotation_quaternion=orient
        film.data.dof.focus_distance=max(.11,(focus-pos).dot(orient@V((0,0,-1))))
        for key in ("location","rotation_quaternion"):film.keyframe_insert(key,frame=first+k)
        film.data.keyframe_insert('dof.focus_distance',frame=first+k)
        if k==0:eye0=list(pos)
        eye1=list(pos)
    s.timeline_markers.new(anchor.name,frame=first)
    return dict(camera=idx,caption=anchor.name,begin=first,finish=last,centre=first+duration//2,
                frames=duration,travel=[right,forward,lift],from_m=eye0,to_m=eye1,focus_m=dof0,aperture=aperture,lens=lens0,ambience=sound)
def tray_for(tag):
    # Only the separate, portrait print recreates the second breakfast setup.
    return "seaward" if tag=="72" else "house" if tag in ("71","73","81","82","104","105","151") else "away"
def light_nodes():
    g=s.world.node_tree.nodes
    nodes=[n.inputs[0]for n in g if n.name.startswith('Sky / ')]
    for name,slot in (('Bearing','Rotation'),('Bearing','Scale'),('Horizon',1),('Eye response',2),('Atmosphere','Strength'),('Marine haze',0),('Last light direction',1),('Light over reef',0),('Solar axis',1)):
        nodes.append(g[name].inputs[slot])
    nodes.extend([g[k].outputs[0] for k in ('First light','Low sky','Blue hour factor','Rain curtain')])
    return nodes
def keyvalue(target,path,frame):
    if not target.keyframe_insert(data_path=path,frame=frame):
        raise RuntimeError("Failed to store "+str(target)+" "+path)
def store_light(key,frame):
    weather(key)
    for ob in outer_swell:switch_object(ob,key=='squall',frame)
    switch_object(small_launch,key=='arrival',frame)
    for v in light_nodes():keyvalue(v,'default_value',frame)
    keyvalue(s,'view_settings.exposure',frame)
    keyvalue(sun,'rotation_euler',frame)
    for channel in ('energy','color','angle'):keyvalue(sun.data,channel,frame)
    ocean=bpy.data.materials['Open lagoon • capillary waves'].node_tree.nodes['Reflecting sky']
    keyvalue(ocean.inputs['Color'],'default_value',frame)
    keyvalue(reef_light,'default_value',frame)
    for ob,_,_,_ in room_exposures:
        keyvalue(ob.data,'energy',frame);keyvalue(ob.data,'color',frame)
    for ob in (cloud_key,cloud_fill):keyvalue(ob.data,'energy',frame)
    foamshader=next(n for n in spume.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    keyvalue(foamshader.inputs['Emission Strength'],'default_value',frame)
def switch_object(item,hidden,frame):
    item.hide_viewport=hidden
    item.hide_render=hidden
    for prop in ['hide_viewport','hide_render']:keyvalue(item,prop,frame)
def house_lights(key,frame):
    switch_lights(key)
    for lamp0,watts in lightobjects:keyvalue(lamp0.data,'energy',frame)
    for member in [*dayobjects,*lighting_elements]:switch_object(member,member.hide_render,frame)
    for m in [fcore,fwick,led]:
        n=next(op for op in m.node_tree.nodes if op.type=='BSDF_PRINCIPLED')
        keyvalue(n.inputs["Emission Strength"],"default_value",frame)
def float_motion(plate,first,last):
    yaw=-25.7 if plate=="seaward" else 132.87
    for f in sorted(set([first,last]+list(range(first,last,4)))):
        t=(f-1)/24.
        z=-.041+.0029*sin(5.61*t+.226)+.0012*cos(8.26*t)
        x=1.864+.019*sin(t*1.016)+.0032*cos(1.876*t)
        y=10.917+.012*cos(t*1.178)+.0031*sin(3.517*t)
        if plate=="seaward":x+=.019;y+=.159
        theta=radians(yaw+1.241*sin(t*.69)+.168*sin(t*1.3))
        float_root.matrix_world=H@T(x,y,z,theta)@R(.00573*sin(t*4.28))@R(.00754*cos(t*4.72),'Y')
        keyvalue(float_root,'location',f)
        keyvalue(float_root,'rotation_euler',f)
def flicker(first,last):
    for light,power in lightobjects:
        if not (.58<power<.59 or .331<power<.339):continue
        for f in range(first+2,last+1,2):
            light.data.energy=power*(1.+.055*cos(f*.351)+.031*sin(f*.773)+.025*cos(f*1.16))
            keyvalue(light.data,'energy',f)
def make_cut():
    time=1
    cine=[];holds={};old_weather=None;old_plate=None;old_lighting=None
    def state(key,plate,first,last):
        nonlocal old_weather,old_plate,old_lighting
        illumination=key if key in ('after','lights','blue') else 'day'
        if key!=old_weather:store_light(key,first)
        if illumination!=old_lighting:house_lights(key,first)
        if plate!=old_plate:
            for item in float_root.children:switch_object(item,plate=='away',first)
        if plate!='away':float_motion(plate,first,last)
        if key=='after':flicker(first,last)
        holds.setdefault((key,plate),(first+last)//2)
        old_weather,old_plate,old_lighting=key,plate,illumination
    for j,cue in enumerate(edit):
        idx,frames=cue[:2]
        tag=str(idx).zfill(2)
        key=look_for(tag);plate=tray_for(tag)
        state(key,plate,time,time+frames-1)
        cut=camera_keys(cue,time)
        cut.update(dict(order=j+1,sky=key,tray=plate))
        cine.append(cut)
        time+=frames
    # Reserve a frame for any print-only illumination, then hold midday for the walk.
    slots=[]
    cameras=sorted([o for o in s.objects if o.type=="CAMERA" and o.name.split()[0].isnumeric()],key=lambda o:int(o.name.split()[0]))
    for o in cameras:
        tag=o.name.split()[0]
        key=look_for(tag);plate=tray_for(tag)
        if (key,plate) not in holds:
            state(key,plate,time,time)
            slots.append(dict(camera=tag,sky=key,tray=plate,frame=time))
            time+=1
        nframe=next((c['centre'] for c in cine if c['camera']==int(tag)),holds[key,plate])
        if tag in ('179','191'):
            # Use the motion phase of the actual living-room shot.
            nframe=next(c['centre'] for c in cine if c['camera']==33)
        o['Print frame']=nframe
        o['Print ratio']=float(ratios.get(tag,16./9))
        o['Sky']=key
        o['Tray']=plate
    state("noon","house",2501,2501)
    s['Walk frame']=2501
    # No discontinuity between the last and first shutter on either side of a cut.
    switch=set(c['finish'] for c in cine)
    for host in [film,film.data,float_root]:
        for fc in host.animation_data.action.fcurves:
            for p in fc.keyframe_points:
                axis=fc.data_path
                linear=axis in ('location','rotation_quaternion','rotation_euler','dof.focus_distance')
                p.interpolation='LINEAR' if linear and round(p.co[0]) not in switch else 'CONSTANT'
            fc.update()
    for host in [s,s.world.node_tree,sun,sun.data,cloud_key.data,cloud_fill.data]+[o.data for o,_,_,_ in room_exposures]+[o.data for o,w in lightobjects]+list(float_root.children)+lighting_elements+dayobjects+outer_swell+[small_launch]+[m.node_tree for m in (fcore,fwick,led)]:
        curve_interpolation(host,'CONSTANT')
    for mat0 in [spume,bpy.data.materials['Open lagoon • capillary waves'],bpy.data.materials['Coral sand • suspended light']]:
        for fc in mat0.node_tree.animation_data.action.fcurves:
            if any(name in fc.data_path for name in ('Reflecting sky','Principled','Shoal scatter')):
                for p in fc.keyframe_points:p.interpolation='CONSTANT'
                fc.extrapolation='CONSTANT';fc.update()
    result=dict(fps=s.render.fps,length=s.frame_end,duration=s.frame_end/24,cuts=cine,
               prints=[dict(name=o.name,frame=o["Print frame"],aspect=o["Print ratio"],sky=o['Sky'],tray=o['Tray']) for o in cameras],
               print_only=slots)
    return result
story=make_cut()
# The burner catches briefly in the open kitchen shot. No external cache.
import flare
hot_takes=[(k['begin'],k['centre'],k['finish']) for k in story['cuts'] if k['camera'] in (13,176)]
if hot_takes:flare.put(s,pass_frame,hot_takes)


def organise():
    # Gather the preset cameras by subject and keep the two moving cameras distinct.
    parent=bpy.data.collections.new("Views / Print cameras")
    s.collection.children.link(parent)
    groups=[]
    for name in ["01   Island and lagoon","02   146 room and water","03   Jetty and gardens","04   Hawker","05   Main pool and bar","06   Arrival, Spa and other shores","07   Light, meals and details"]:
        c=bpy.data.collections.new('Views / '+name)
        parent.children.link(c)
        groups.append(c)
    buckets=[
        {1,16,17,48,52,75,85,121,122,123,124,125,126,127,136,147,148,160,170,171,172,173,174,175,183,186,187,189,190,195,196,197,198,199,200,201,202,206},
        {2,3,4,5,6,7,21,22,23,25,26,27,30,31,32,33,35,36,40,41,42,43,44,74,106,107,108,109,110,111,140,141,142,143,144,145,146,149,150,152,159,179,180,181,182,184,185,191,203,204,207},
        {8,9,10,19,45,46,47,53,55,87,91,92,93,94,95,96,112,128,129,130,131,132,161,162,163,205},
        {11,12,13,14,20,28,29,34,37,38,39,54,68,69,70,76,99,113,114,115,116,117,118,119,120,153,154,155,156,157,164,165,176,177,178,193,194},
        {15,49,50,56,77,78,84,88,89,90,134,135,137,139,158},
        {18,24,51,57,58,59,60,61,62,63,64,65,66,67,79,80,86,97,98,138,166,167,168,169,188,192}]
    for o in sorted(list(s.objects),key=lambda v:v.name):
        if o.type!='CAMERA' or o==film:continue
        cat=next((i for i,b in enumerate(buckets) if int(o.name.split()[0]) in b),6)
        for c in list(o.users_collection):c.objects.unlink(o)
        groups[cat].objects.link(o)
    oldgroup('07').name="07   /   Western arc • fifteen exteriors"
    oldgroup('06').name="06   /   Eastern arc • thirteen neighbours"
    oldgroup('10').name="10   /   Beach courts • exterior shells"
    oldgroup('16').name="Motion / December 2023"
    for c in list(bpy.data.collections):
        if not c.children and not c.objects:bpy.data.collections.remove(c)
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type!='SUN':
            info='After dusk' if o in duskset else 'Bounce'
            o.data.name=info+' / '+o.data.type
    # Only packed sources are used. Remove orphan images and obsolete curves
    # from the loaded baseline without purging any active part of this project.
    bpy.data.orphans_purge(do_recursive=True)
duskset=set(item[0] for item in lightobjects)
organise()

def install_walk():
    # Native linked scene. The same objects, light rigs and materials are used by
    # both scenes. The offset keeps the walk in uninterrupted midday weather.
    walkscene=s.copy()
    walkscene.name='Walk · 146 to Hawker'
    walkscene.timeline_markers.clear()
    first=2501
    cam=make_camera(walkscene.collection,"Walk • 1.585 m")
    track=evaluate(json.loads((base/'calibration/path.json').read_text()))
    last=add_keys(cam,track,first,True)
    walkscene.frame_start=first
    walkscene.frame_end=last
    walkscene.frame_preview_start=first;walkscene.frame_preview_end=last
    walkscene.use_preview_range=False
    walkscene.camera=cam
    walkscene.render.filepath='//walk/'
    walkscene.render.use_compositing=False
    walkscene.frame_set(first)
    def mark0(target):
        return first+round(min(track,key=lambda p:abs(p[0]-target))[3]*24)
    # Adapt slowly through the shaded path. Only the Walk exposure changes.
    if walkscene.animation_data:
        walkscene.animation_data.action=walkscene.animation_data.action.copy()
    for d,add in [(250.,.0),(275.,.413),(338.,.518),(406.,.404),(490.,.368),(539.,.156),(558.,.022),(579.,.0)]:
        walkscene.view_settings.exposure=looks['noon'][6]+add
        keyvalue(walkscene,'view_settings.exposure',mark0(d))
    for ch in walkscene.animation_data.action.fcurves:
        if ch.data_path!='view_settings.exposure':continue
        for point in ch.keyframe_points:
            if point.co.x>=first:point.interpolation='LINEAR'
        ch.update()
    walkscene.frame_set(first)
    stops=[]
    for label,u in [('Room 146',.0),('Terrace',5.71),('Door',18.72),('Jetty head',24.01),('Spa',77.1),('Turn ashore',214.827),('Palm avenue',265.813),('Village',360.),('Gardens',446.),('Plaza',562.541),('Hawker',621.923),('Table',640.1)]:
        frame=mark0(u) if label!="Table" else last
        walkscene.timeline_markers.new(label,frame=frame)
        stops.append((label,frame))
    story['walk']=dict(scene=walkscene.name,camera=cam.name,start=first,end=last,stations=len(track),duration=(last-first+1)/24,metres=track[-1][0],stops=stops)
    return walkscene
walkscene=install_walk()
def ready():
    f=next(c['centre']for c in story['cuts']if c['camera']==149)
    s.frame_set(f);s.camera=film
    s.frame_preview_start=1;s.frame_preview_end=s.frame_end;s.use_preview_range=False
    s['Home frame']=f
    s['Work']='Miriandhoo · December 2023'
    s['Edit']='Camera edits, illumination, foam, rollers, tray, fan, flame and breeze are native keyframes.'
    s['Walk']='Switch to the Walk scene. Same editable island, one continuous camera. No scripts.'
    s['Site note']='Visual reconstruction based on photographs. The number marks the chosen end villa. Coordinates are relative metres.'
    story['home']=f;story['film_scene']=s.name;story['film_camera']=film.name
    story['version']=bpy.app.version_string
    story['water_count']=1+sum(len(a)for a in water_transforms);story['land_count']=len(beachanchors)
    docs=base/'calibration'/'timeline.json'
    docs.write_text(json.dumps(story,ensure_ascii=False,indent=2))
    note=bpy.data.texts.new("00 · 使用说明.txt")
    note.use_module=False
    note.write('MIRIANDHOO     /     DECEMBER 2023\n\n')
    note.write('当前场景为 4K 短片，24 fps。打开时停在水屋内。F12 渲染当前画面。\n')
    note.write('上方切换到 Walk · 146 to Hawker，播放同一座岛上的连续步行。\n')
    note.write('两套镜头共享场景中的物体与材质。只含图像和动画。声音在另存的影片中。\n')
    note.write('米制相对坐标。门牌为场景编号，尺度、内装、天空与其他客房为参考图重建。\n')
    note.write('本工程不需要启动脚本、网络和外部材质目录。可在首选项中启用兼容的渲染设备。\n\n')
    note.write('短片起止帧    /    机位\n')
    for cut in story['cuts']:note.write(f"{cut['begin']:4d} – {cut['finish']:4d}    {cut['caption']}\n")
    note.write('\nWalk 导览\n')
    for label,frame in story['walk']['stops']:note.write(f'{frame:5d}    {label}\n')
    note.write('\n独立摄影机在 Views 中。先回短片场景，再用表中帧号调出对应光照和早餐状态。\n')
    note.write('选择摄影机后 Ctrl + 小键盘 0，切换当前活动摄影机。竖图另调输出比例。\n')
    note.write('拍照帧     宽/高      机位\n')
    for a in story['prints']:note.write(f"{a['frame']:5d}    {a['aspect']:.4f}    {a['name']}\n")
    for sc in [s,walkscene]:
        sc.render.use_overwrite=False
        sc.render.use_file_extension=True
        sc.render.use_persistent_data=True
    bpy.context.view_layer.objects.active=film
    for ob in bpy.context.selected_objects:ob.select_set(False)
    film.select_set(True)
    bpy.context.view_layer.update()
    print("CUE SHEET",len(story['cuts']),s.frame_end,s.frame_current,len(story['prints']),story['walk']['end'],flush=True)
ready()
