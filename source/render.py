"""Rerender the independent Blender file. Works without the construction tree.
Paths with spaces are supported. Use --help for options. No network or add-ons.
"""
import argparse,bpy,sys,os,time,math,json
from pathlib import Path
from device import device,frame_checked

def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("mode",choices=("still","frames","movie","scan","walk","stroll"))
    p.add_argument("idx",nargs="*",help="still camera ids, single frame numbers, or first last for a range")
    p.add_argument("--size",type=int,default=3840,help="height of a vertical still, width otherwise")
    p.add_argument("--samples",type=int,default=96)
    p.add_argument("--ratio",type=float)
    p.add_argument("--threshold",type=float,default=0.0)
    p.add_argument("--denoise",choices=("OPENIMAGEDENOISE","OPTIX","NONE"),default="OPENIMAGEDENOISE")
    p.add_argument("--format",choices=("PNG","JPEG","OPEN_EXR"),default="PNG")
    p.add_argument("--quality",type=int,default=99)
    p.add_argument("--depth",type=int,default=8,choices=[8,16])
    p.add_argument("--step",type=int,default=1)
    p.add_argument("--prefix",default="")
    p.add_argument("--quick",action="store_true")
    p.add_argument("--overwrite",action="store_true")
    p.add_argument("--route",type=Path,default=Path(__file__).resolve().parents[1]/"calibration/path.json")
    p.add_argument("--mask",type=Path,help="folder that must not exist in the isolated process")
    p.add_argument("--raw",action="store_true",help="disable the native compositor for a diagnostic")
    return p.parse_args()
def renderopt(s,a):
    r=s.render
    r.resolution_percentage=100
    r.use_persistent_data=True
    r.use_overwrite=a.overwrite
    r.use_placeholder=False
    r.resolution_x=a.size
    r.resolution_y=round(a.size*9/16)
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.use_file_extension=True
    r.image_settings.file_format=a.format
    r.image_settings.color_mode="RGB"
    if a.format=="PNG":
        r.image_settings.color_depth=str(a.depth)
        r.image_settings.compression=18
    elif a.format=="OPEN_EXR":
        r.image_settings.color_depth="16"
        r.image_settings.exr_codec="ZIP"
    else:
        r.image_settings.quality=a.quality
    c=s.cycles
    c.use_auto_tile=False
    c.samples=a.samples
    c.seed=231223
    c.use_animated_seed=False
    c.adaptive_threshold=a.threshold
    c.use_adaptive_sampling=a.threshold>0
    c.adaptive_min_samples=max(4,min(a.samples//3,12 if a.samples<74 else 16))
    c.use_denoising=(a.denoise!="NONE")
    if c.use_denoising:
        c.denoiser=a.denoise if c.device=="GPU" else "OPENIMAGEDENOISE"
        c.denoising_input_passes="RGB_ALBEDO_NORMAL"
        c.denoising_prefilter="ACCURATE" if not a.quick else "FAST"
        c.denoising_use_gpu=c.device=="GPU"
    if a.quick:
        c.max_bounces=6
        c.diffuse_bounces=2
        c.glossy_bounces=2
        c.transmission_bounces=6
        c.sample_clamp_indirect=5.5
    if a.raw:
        r.use_compositing=False
def main(a):
    if a.mask is not None:
        assert not a.mask.exists(),str(a.mask)+" is still accessible"
    dest=a.out.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.scene.resolve()),load_ui=False,use_scripts=False)
    if a.mode in ("walk","stroll"):
        other=next(w for w in bpy.data.scenes if w.name.startswith("Walk"))
        bpy.context.window.scene=other
    elif a.mode in ("still","scan"):
        library=next((w for w in bpy.data.scenes if w.name.startswith("Stills")),None)
        if library:bpy.context.window.scene=library
    else:
        film=next((w for w in bpy.data.scenes if w.name.startswith("Film")),None)
        if film:bpy.context.window.scene=film
    s=device()
    print("OPEN",bpy.app.version_string, s.name, len(s.objects),s.frame_start,s.frame_end,s.camera.name,"isolation", None if not a.mask else not a.mask.exists(),flush=True)
    renderopt(s,a)
    r=s.render
    if a.mode in ("movie","scan","walk"):
        if a.mode=="scan":
            from scan import prepare
            prepare(s,a.route,dest)
        if a.idx:
            lo,hi=map(int,a.idx)
            assert s.frame_start<=lo<=hi<=s.frame_end
            s.frame_start,s.frame_end=lo,hi
        s.frame_step=a.step
        r.filepath=str(dest/(a.prefix+'####'))
        print("SEQUENCE",s.frame_start,s.frame_end,s.frame_step,flush=True)
        bpy.ops.render.render(animation=True)
        return
    for tag in a.idx:
        start=time.time()
        is_still=(a.mode=="still")
        if is_still:
            n=str(int(tag)).zfill(2)
            camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.split()[0]==n)
            aspect=a.ratio or camera.get("Print ratio",16/9)
            frame_checked(s,int(camera.get("Print frame",1)))
            s.camera=camera
            r.resolution_x=round(min(a.size,a.size*aspect))
            r.resolution_y=round(min(a.size,a.size/aspect))
        else:
            n=str(int(tag)).zfill(4)
            frame_checked(s,int(tag))
        path=dest/(a.prefix+n+r.file_extension)
        if path.exists() and not a.overwrite:
            print("EXISTS",path,flush=True)
            continue
        r.filepath=str(path)
        print("SHOT",n,s.camera.name,"frame",s.frame_current,"exposure",round(s.view_settings.exposure,3),r.resolution_x,r.resolution_y,flush=True)
        bpy.ops.render.render(write_still=True)
        print("FINISHED",n,"elapsed",round(time.time()-start,2),flush=True)
if __name__=="__main__":main(cli())

