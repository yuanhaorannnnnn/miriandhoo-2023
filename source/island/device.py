"""Use a Cycles device available to *this process*, without storing preferences."""
import os
import bpy

def device():
    s=bpy.context.scene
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

