"""Build the edition's final editable master from the first shooting file.
Move the food on its supports, read the plate and shoreline materials,
recalibrate two SUN curves and up to four existing
water-node sockets only for the dawn range 1..96. Nothing is auto-executed.
Never overwrite an earlier .blend or its log.
Usage in bpy 4.3.0: revision.py EARLY POSE_JSON DAWN_JSON NEW_BLEND LOG_JSON
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
import numpy as np
from plate_pose import apply,vertices,dish
from on_plate import sha
from horizon import water
from inserts import carved,apply_shore
from glaze import accept as dishes
def changes(settings):
    sun=bpy.data.objects['Sun'].data
    sea=bpy.data.materials['Open lagoon • capillary waves']
    last,slope,inp,wind=water(sea.node_tree)
    nt=sea.node_tree
    assert sun.type=='SUN'and sun.name=='December • east'
    assert slope.clamp and slope.interpolation_type=='LINEAR'
    assert not wind.inputs[1].is_linked and wind.inputs[0].is_linked
    ent=wind.inputs[0].links[0].from_socket
    baseWind=nt.animation_data.action.fcurves.find(ent.path_from_id('default_value'))
    assert baseWind is not None
    wind48=baseWind.evaluate(48)
    assert abs(wind48-settings['wind'])<1.e-6
    s0=sun.animation_data.action
    assert s0 and s0.users==1 and nt.animation_data.action.users==1
    changed=[]
    for x,value,original in [('energy',.0151*settings['gain'],.0151),('angle',settings['diameter'],.016)]:
        fc=s0.fcurves.find(x)
        one,two=fc.keyframe_points[:2]
        assert one.co.x==1. and two.co.x==97. and one.interpolation=='CONSTANT'
        assert abs(one.co.y-original)<1.e-6 and not fc.modifiers
        before=[fc.evaluate(t)for t in range(97,17815)]
        one.co.y=value
        fc.update()
        assert all(abs(fc.evaluate(t)-value)<1.e-6 for t in [1,48,49,96.999])
        assert before==[fc.evaluate(t)for t in range(97,17815)]
        changed.append(dict(action=s0.name,property=x,before=original,value=value,end=96))
    a=nt.animation_data.action
    for k,(x,base) in enumerate([('near',0.),('far',1850.),('minimum',.012),('maximum',.084)],1):
        new=settings[x]
        socket=slope.inputs[k]
        prop=socket.path_from_id('default_value')
        before=float(socket.default_value)
        assert not socket.is_linked and abs(before-base)<1.e-6 and a.fcurves.find(prop)is None
        if abs(new-before)<1.e-6:continue
        fc=a.fcurves.new(data_path=prop,action_group='First light above the reef')
        a0=fc.keyframe_points.insert(1.,new)
        a0.interpolation='CONSTANT'
        a1=fc.keyframe_points.insert(97.,before)
        a1.interpolation='CONSTANT'
        fc.update()
        assert all(abs(fc.evaluate(t)-new)<1.e-6 for t in [1,48,49,96.999])
        assert all(fc.evaluate(t)==before for t in range(97,17815))
        changed.append(dict(action=a.name,property=prop,before=before,value=new,end=96))
    return changed
def build(early,pose,dawn,end,record):
    assert bpy.app.version[:3]==(4,3,0)
    assert early.is_file() and not early.is_symlink()
    for p in (end,record):
        p.parent.mkdir(exist_ok=True,parents=True)
        assert not p.exists() and not p.is_symlink()
    cfg=json.loads(dawn.read_text())
    geom=json.loads(pose.read_text())
    bpy.ops.wm.open_mainfile(filepath=str(early),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    assert s.name.startswith('Film') and s.frame_current==16219 and s.camera.name.startswith('When the wind')
    bpy.context.evaluated_depsgraph_get()
    assert len(bpy.data.scenes)==3
    src=dish()
    out=dict(blender=bpy.app.version_string,initial=sha(early),script=sha(Path(__file__)),
       pose=sha(pose),sky=sha(dawn),references={tag:sha(Path(__file__).with_name(tag))for tag in
        ['on_plate.py','plate_pose.py','horizon.py','inserts.py','glaze.py','prelude.py']},centre=src.data.name,scene=s.name,frame=s.frame_current)
    original,out['food']=carved(pose.parent,vertices(src),geom)
    out['geometry']=apply(src,original,geom)
    out['changes']=changes(cfg)
    out['shore']=apply_shore(pose.parent)
    out['coating']=dishes(pose.parent)
    bpy.context.view_layer.update()
    s.frame_set(16219)
    assert s.render.engine=='CYCLES' and s.cycles.device=='CPU'
    assert s.camera.name.startswith('When the wind') and s.frame_current==16219
    assert not bpy.utils.blend_paths(packed=False)
    assert all(not t.use_module for t in bpy.data.texts)
    assert len([im for im in bpy.data.images if im.packed_files])==46+int(out['shore'] is not None)
    for sc in bpy.data.scenes:
        assert abs(sc.view_settings.exposure-sc.animation_data.action.fcurves.find('view_settings.exposure').evaluate(sc.frame_current))<1.e-5
    assert sha(early)==out['initial']
    ok=bpy.ops.wm.save_as_mainfile(filepath=str(end),compress=True,relative_remap=False,check_existing=False)
    assert 'FINISHED'in ok and end.stat().st_size>1000000000
    out['master']=sha(end)
    record.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
    print('TAKE',out['initial'],out['master'],out['geometry'],out['changes'],flush=True)
if __name__=='__main__':build(*(Path(v).resolve()for v in sys.argv[1:6]))
