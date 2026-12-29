"""Investigation of the long lens looking into very low sun.
Uses only a working copy in RAM. Does not change the published shot,
add a painted light or save any Blender file. Input and outputs are local.
Run with bpy Python: source/grazing.py FILE.blend FRESH_DIR
"""
import math,sys,hashlib,json,time
from pathlib import Path
import bpy
from render import cli,renderopt,device,frame_checked
def digest(file):
    with file.open('rb')as f: return hashlib.file_digest(f,'sha256').hexdigest()
def pin(light):
    # Avoid mixing two animation evaluations across independent probes.
    ani=light.animation_data
    if ani and ani.action:
        for fc in ani.action.fcurves:
            if fc.data_path in ('angle','energy'):
                fc.mute=True
def water_roughness(label):
    nt=bpy.data.materials['Open lagoon • capillary waves'].node_tree
    socket=nt.nodes['Reflecting sky'].inputs['Roughness']
    prev=socket.links[0].from_socket
    g=nt.nodes.new('ShaderNodeMapRange')
    g.name='Offshore unresolved slopes'
    g.location=(prev.node.location[0],prev.node.location[1]-362.)
    g.clamp=True
    g.interpolation_type='SMOOTHSTEP'
    nt.links.new(prev.node.inputs[0].links[0].from_socket,g.inputs[0])
    g.inputs[1].default_value=130.
    g.inputs[2].default_value=920.
    g.inputs[3].default_value=.012
    g.inputs[4].default_value=.20
    nt.links.new(g.outputs[0] if label else prev,socket)
    return g,nt,prev,socket
def experiment():
    file,folder=map(lambda x:Path(x).resolve(),sys.argv[1:3])
    folder.mkdir(parents=True,exist_ok=False)
    result=dict(master=digest(file),records=[])
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('Stills'))
    s=device()
    s.camera=next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith('133 '))
    frame_checked(s,int(s.camera.get('Print frame')))
    assert s.frame_current==49
    sys.argv=['glint',str(file),str(folder),'still','--size','2560','--samples','96','--threshold','.015']
    a=cli();renderopt(s,a);r=s.render
    r.use_border=True;r.use_crop_to_border=True;r.use_compositing=False
    r.border_min_x=.31;r.border_max_x=.65;r.border_min_y=.30;r.border_max_y=.59
    suns=[c for c in s.objects if c.type=='LIGHT' and c.data.type=='SUN' and c.data.energy>0 and not c.hide_render]
    assert len(suns)==1,[(o.name,o.data.energy)for o in suns]
    sun=suns[0].data
    energy,angle=sun.energy,sun.angle
    pin(sun)
    g,nt,prev,socket=water_roughness(False)
    original=tuple(s.camera.matrix_world.translation)
    print('PROBE',s.camera.name,original,'key sun',sun.name,energy,angle,flush=True)
    result.update(device=s.cycles.device,source=digest(Path(__file__)),frame=s.frame_current,
                  angle=angle,energy=energy,size=[r.resolution_x,r.resolution_y],camera=original,
                  border=[r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y],spp=a.samples,threshold=a.threshold)
    for key,k,size,rough in [('source',1,angle,None),('no-direct',0,angle,None),('disc',1,.0093,None),
                             ('wind',1,angle,.173),('far',1,angle,.278),('wind-disc',1,.0093,.209)]:
        sun.energy=energy*k;sun.angle=size
        if rough:g.inputs[4].default_value=rough
        nt.links.new(g.outputs[0] if rough else prev,socket)
        s.view_layers[0].update()
        target=folder/(key+'.png');r.filepath=str(target)
        start=time.monotonic()
        bpy.ops.render.render(write_still=True)
        assert abs(sun.energy-energy*k)<1.e-6 and abs(sun.angle-size)<1.e-6
        assert max(abs(x-y) for x,y in zip(original,s.camera.matrix_world.translation))<1.e-6
        print('PROBED',key,round(time.monotonic()-start,3),flush=True)
        result['records'].append(dict(key=key,sun_power=sun.energy,angular_diameter=sun.angle,
                                     roughness=rough,sha256=digest(target),ev=s.view_settings.exposure))
        (folder/'readings.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':experiment()
