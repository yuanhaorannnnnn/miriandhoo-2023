"""Apply selected edition five passes to the newly generated island.
The same code builds the master or renders an uncommitted set of changes."""
import sys,os,time,json,argparse
from pathlib import Path
sys.dont_write_bytecode=True
srcdir=Path(__file__).resolve().parent
sys.path.insert(0,str(srcdir))
def part(name):
    path=srcdir/(name+'.py')
    starttime=time.time()
    exec(compile(path.read_text(),str(path),'exec'),globals())
    print('APPLIED',name,round(time.time()-starttime,2),flush=True)
part('prelude')
p=argparse.ArgumentParser()
p.add_argument('--passes',default='')
p.add_argument('--source',type=Path,default=BASE)
p.add_argument('--save',type=Path)
p.add_argument('--dest',type=Path)
p.add_argument('--shots',nargs='+',default=[])
p.add_argument('--edge',type=int,default=1440)
p.add_argument('--samples',type=int,default=32)
p.add_argument('--threshold',type=float,default=0.)
p.add_argument('--denoise',default='OPENIMAGEDENOISE')
p.add_argument('--motion',nargs=2,type=int)
p.add_argument('--fixed',type=int)
p.add_argument('--crop',nargs=4,type=float)
p.add_argument('--full',action='store_true')
p.add_argument('--preview',action='store_true')
a=p.parse_args()
load(a.source.resolve(),bool(a.save))
for cmd in a.passes.split(','):
    if cmd:part(cmd)
if a.save:
    path=a.save.resolve()
    assert not path.exists() and ROOT in path.parents
    path.parent.mkdir(exist_ok=True,parents=True)
    s.render.use_persistent_data=False
    for sc in D.scenes:sc.cycles.device='CPU'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    print('SAVED',path,path.stat().st_size,flush=True)
if a.shots or a.motion:
    from device import device
    from render import renderopt
    s=device()
    assert a.dest
    dpath=a.dest.resolve()
    dpath.mkdir(exist_ok=True,parents=True)
    r=s.render
    renderopt(s,argparse.Namespace(size=a.edge,threshold=a.threshold,denoise=a.denoise,samples=a.samples,format='PNG',depth=8,quick=a.preview,overwrite=True,raw=not a.full))
    if a.crop:
        r.use_border=r.use_crop_to_border=True
        r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=a.crop
    if a.motion:
        r.filepath=str(dpath/'####')
        s.frame_start,s.frame_end=a.motion
        r.threads_mode='FIXED';r.threads=len(os.sched_getaffinity(0))
        if a.fixed:s.camera=shot(a.fixed)
        print('RUN',s.camera.name,s.frame_start,s.frame_end,flush=True)
        bpy.ops.render.render(animation=True)
    for token in a.shots:
        if token.startswith('f'):
            s.camera=O('December • moving')
            s.frame_set(int(token[1:]));aspect=16/9
        else:
            idx,_,fr=token.partition('@')
            o=shot(idx)
            aspect=o['Print ratio']
            s.frame_set(int(fr or o['Print frame']))
            s.camera=o
        r.resolution_x=round(a.edge*min(1,aspect));r.resolution_y=round(a.edge*min(1,1/aspect))
        r.filepath=str(dpath/(token+'.png'))
        if "before_shot" in globals():before_shot(token)
        st=time.time()
        print('SHOT',token,s.camera.name,s.frame_current,s.view_settings.exposure,r.resolution_x,r.resolution_y,flush=True)
        bpy.ops.render.render(write_still=True)
        print('DONE',token,round(time.time()-st,2),flush=True)
