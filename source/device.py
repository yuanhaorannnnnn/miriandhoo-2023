"""Use a Cycles device available to *this process*, without storing preferences."""
import os
import bpy

def frame_checked(s,frame):
    # Original RNA must catch up with the evaluated dependency graph before
    # writing a photo. An inactive scene can be a single evaluation behind.
    s.frame_set(frame)
    action=s.animation_data.action if s.animation_data else None
    fc=action.fcurves.find('view_settings.exposure') if action else None
    if fc:
        expect=fc.evaluate(frame)
        if abs(s.view_settings.exposure-expect)>.00001:
            bpy.context.view_layer.update()
            s.frame_set(frame)
        assert abs(s.view_settings.exposure-expect)<.00001,(s.name,frame,s.view_settings.exposure,expect)
    return s.view_settings.exposure

def device():
    s=bpy.context.scene
    bpy.context.evaluated_depsgraph_get()
    frame_checked(s,s.frame_current)
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    p=bpy.context.preferences.addons['cycles'].preferences
    wanted=os.environ.get("DEVICE","AUTO").upper()
    options=("OPTIX","CUDA","HIP","METAL","ONEAPI") if wanted=="AUTO" else [wanted]
    if wanted!="CPU":
        for key in options:
            try:
                p.compute_device_type=key
                p.refresh_devices()
                if not any(d.type==key for d in p.devices):
                    continue
                for d in p.devices:d.use=(d.type==key)
                s.cycles.device="GPU"
                print("Local render device",key,[d.name for d in p.devices if d.use],flush=True)
                break
            except (TypeError, ValueError,RuntimeError):
                continue
    if s.cycles.device=="CPU":
        print("Local render device CPU",flush=True)
    return s

