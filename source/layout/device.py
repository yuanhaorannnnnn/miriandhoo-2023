import bpy


def device():
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.refresh_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "GPU"
    return s


if __name__ == "__main__":
    s = device()
    s.render.resolution_percentage = 25
    s.cycles.samples = 8
    bpy.ops.render.render()
