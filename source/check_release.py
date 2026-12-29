"""Compare scripted release settings in two saved Blender files, read-only."""
import bpy,sys,json,hashlib
from pathlib import Path
def digest(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def load(p):
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=True,use_scripts=False)
    dg=bpy.context.evaluated_depsgraph_get()
    data=bpy.data
    sc=bpy.context.scene
    assert not bpy.utils.blend_paths(packed=False) and not data.libraries and not data.cache_files
    assert not any(x.use_module for x in data.texts)
    assert sc.use_preview_range and (sc.frame_preview_start,sc.frame_preview_end)==(16198,16437)
    assert sc.render.fps==24 and sc.render.fps_base==1 and sc.frame_current==16219
    assert len(data.scenes)==3 and '16198' in data.texts['00 · 第五版使用说明.txt'].as_string()
    values={'ui':[bpy.context.workspace.name,sc.name,sc.frame_current,sc.frame_preview_start,sc.frame_preview_end],
            'notes':{t.name:t.as_string() for t in data.texts},'choices':{},'optics':{},'lights':{},
            'render':{},'collections':{},'tree':{},'surfaces':{}}
    for c in data.collections:
        values['collections'][c.name]=[sorted(o.name for o in c.objects),sorted(o.name for o in c.children),c.hide_render,c.hide_viewport]
    for o in data.objects:
        values['tree'][o.name]=[o.hide_viewport,o.hide_render,sorted(c.name for c in o.users_collection),
           [[m.name,m.type,m.show_render] for m in o.modifiers]]
        if 'Print frame' in o:
            values['choices'][o.name]=[o.get(n)for n in ('Print frame','Print ratio','Sky','Tray')]
    assert len(values['choices'])==303
    for c in data.cameras:
        dof=c.dof
        values['optics'][c.name]=[c.type,c.lens,c.sensor_width,c.sensor_height,c.sensor_fit,c.shift_x,c.shift_y,c.clip_start,c.clip_end,c.ortho_scale,
            dof.use_dof,dof.focus_distance,dof.aperture_fstop,dof.aperture_blades,dof.focus_object.name if dof.focus_object else None]
    for z in data.lights:
        values['lights'][z.name]=[z.type,list(z.color),z.energy,z.use_shadow,
            *[getattr(z,n,None) for n in ('shape','angle','size','size_y','spot_size','shadow_soft_size')]]
    for m in data.materials:values['surfaces'][m.name]=[list(m.diffuse_color),m.metallic,m.roughness,m.use_nodes]
    for s in data.scenes:
        r=s.render
        values['render'][s.name]=[s.world.name,s.camera.name,r.engine,r.resolution_x,r.resolution_y,r.resolution_percentage,
            s.view_settings.view_transform,s.view_settings.look,s.view_settings.gamma,s.view_settings.exposure,r.fps,r.fps_base,
            s.cycles.samples,s.cycles.use_denoising,s.cycles.max_bounces,s.frame_start,s.frame_end,
            sorted((m.frame,m.name)for m in s.timeline_markers)]
    return {k:{'count':len(v),'digest':digest(v)} for k,v in values.items()}
a,b,dest=map(Path,sys.argv[1:4])
a=load(a);b=load(b)
errors=[k for k in a if a[k]!=b[k]]
dest.write_text(json.dumps(dict(original=a,rebuild=b,differences=errors),indent=1)+'\n')
print('Release settings',errors)
assert not errors,errors
