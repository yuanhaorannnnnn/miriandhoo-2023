"""Measure sunlight separately from water roughness. Read the real upstream
value chain. Record the legacy constant result and explicitly apply either
the new distance signal or a fixed roughness. No change saved in the .blend.
"""
from pathlib import Path
import sys,time,json,hashlib
import bpy
from render import cli,renderopt,device,frame_checked
from grazing import pin

def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def water(nt):
    inlet=nt.nodes['Reflecting sky'].inputs['Roughness']
    last=inlet.links[0].from_node
    assert last.type=='MATH'and last.operation=='ADD'
    slope=last.inputs[0].links[0].from_node
    assert slope.name=='Distant mean slope' and slope.type=='MAP_RANGE'
    inp=slope.inputs[0].links[0].from_socket
    assert inp.node.type=='CAMERA' and inp.name=='View Distance'
    wind=last.inputs[1].links[0].from_node
    assert wind.type=='MATH' and wind.operation=='MULTIPLY'
    return last,slope,inp,wind
def run():
    master,folder=map(lambda x:Path(x).resolve(),sys.argv[1:3])
    folder.mkdir(exist_ok=False,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(master),use_scripts=False,load_ui=False)
    bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('Stills'))
    s=device();frame_checked(s,49)
    sys.argv=['horizon',str(master),str(folder),'still','--size','2560','--samples','96','--threshold','.015','--raw']
    a=cli();renderopt(s,a)
    s.camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('133 '))
    r=s.render
    r.use_border=True;r.use_crop_to_border=True
    r.border_min_x=.31;r.border_max_x=.65;r.border_min_y=.30;r.border_max_y=.59
    sun=bpy.data.objects['Sun'].data
    pin(sun)
    sea=bpy.data.materials['Open lagoon • capillary waves']
    nt=sea.node_tree
    last,slope,inp,wind=water(nt)
    common=dict(master=sha(master),script=sha(Path(__file__)),id=133,frame=s.frame_current,
        ev=s.view_settings.exposure,roughness_node=last.name,slope=slope.name,original_min=slope.inputs[3].default_value,
        original_max=slope.inputs[4].default_value,clamp=slope.clamp,wind=wind.inputs[0].links[0].from_socket.default_value,
        sensor=inp.node.name,channel=inp.name,legacy_channel=last.inputs[0].links[0].from_socket.name,
        legacy_minimum=57.,legacy_maximum=745.,tests=[])
    power=sun.energy;diameter=sun.angle
    assert abs(power-.0151)<.00001 and abs(diameter-.016)<.00001
    assert common['clamp'] and common['original_max']<.1
    print('SIGNAL',common,flush=True)
    # Same lens, waves, crop and seed. First do the 2 x 2 on the small sun.
    # Also try a physically connected range, without a simulated air layer.
    for key,gain,angle,mn,mx,x0,x1 in [
        ('a',1.,.016,.012,.084,0.,1850.),
        ('b',1.,.0093,.012,.084,0.,1850.),
        ('c',.1,.0093,.012,.084,0.,1850.),
        ('d',1.,.0093,.012,.012,0.,1850.),
        ('e',.1,.0093,.012,.012,0.,1850.),
        ('f',.1,.0093,.012,.128,57.,745.),
        ('g',.35,.0093,.012,.128,57.,745.),
        ('h',1.,.0093,.012,.128,57.,745.),
        ('i',.22,.0093,.012,.048,0.,580.),
        ('j',.18,.0093,.012,.026,0.,1120.)]:
        sun.energy=power*gain;sun.angle=angle
        for idx,value in enumerate([x0,x1,mn,mx],1):slope.inputs[idx].default_value=value
        s.view_layers[0].update()
        output=folder/(key+'.png')
        r.filepath=str(output)
        then=time.monotonic()
        bpy.ops.render.render(write_still=True)
        assert abs(sun.energy-power*gain)<.000001 and abs(sun.angle-angle)<.000001
        common['tests'].append(dict(key=key,gain=gain,diameter=angle,minimum=mn,maximum=mx,
            near=x0,far=x1,file=output.name,sha256=sha(output),elapsed_s=round(time.monotonic()-then,2)))
        (folder/'record.json').write_text(json.dumps(common,indent=1,ensure_ascii=False)+'\n')
        print('SUN TEST',key,common['tests'][-1]['elapsed_s'],flush=True)
if __name__=='__main__':run()
