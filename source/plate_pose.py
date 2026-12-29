"""Apply one measured support arrangement to an open local mesh.
In the proof mode this only runs in RAM and does not save the source file.
"""
from pathlib import Path
import sys,json,hashlib,time
import bpy
import numpy as np
from on_plate import sha,extract,analyze
def read(p):return json.loads(p.read_text())
def dish():
    o=bpy.data.objects['Beach table / Satay and peanut sauce']
    assert o.data.users==1 and not o.modifiers
    return o
def vertices(o):
    x=np.zeros((len(o.data.vertices),3),dtype='f')
    o.data.vertices.foreach_get('co',x.ravel())
    return x
def change(o,x):
    assert len(o.data.vertices)==len(x) and x.dtype=='f'
    o.data.vertices.foreach_set('co',x.ravel())
    o.data.update()
    bpy.context.view_layer.update()
def apply(o,start,data):
    assert hashlib.sha256(start.tobytes()).hexdigest()==data['original']
    for k,h in data['scripts'].items():assert sha(Path(__file__).with_name(k))==h
    x=start.copy()
    assert data['ranges'][-1]==len(x)
    for j,B in enumerate(data['transforms'],1):
        lo,hi=data['ranges'][j:j+2]
        mat=np.array(B)
        portion=x[lo:hi]
        portion[:]=portion@mat[:3,:3].T+mat[:3,3]
    change(o,x)
    return hashlib.sha256(x.tobytes()).hexdigest()
def pose(s,original,spec,source):
    obj=dish()
    if spec:
        m=read(spec);key=m['sequence']
        digest=apply(obj,original,m)
    else:
        key='before';change(obj,original)
        digest=hashlib.sha256(original.tobytes()).hexdigest()
    vals=extract(s)
    assert digest==hashlib.sha256(vals[0].tobytes()).hexdigest()
    d=analyze(*vals)
    for a in d:
        assert not any(b['crossings']for b in a['contacts'])
        print('SUPPORT',key,a['id'],[(b['support'],b['nearest_mm'],b['range_mm'].get('0.5'))for b in a['contacts']],flush=True)
    return dict(source=source,script=sha(Path(__file__)),specification=sha(spec) if spec else None,id=key,geometry=digest,contacts=d,images=[])
def run():
    from render import device,frame_checked,renderopt,cli
    master,dest=map(lambda x:Path(x).resolve(),sys.argv[1:3])
    variants=[None if k=='before' else Path(k).resolve()for k in sys.argv[3:]]
    assert variants
    dest.mkdir(exist_ok=False,parents=True)
    h=sha(master)
    bpy.ops.wm.open_mainfile(filepath=str(master),use_scripts=False,load_ui=False)
    bpy.context.window.scene=next(c for c in bpy.data.scenes if c.name.startswith('Stills'))
    s=device();frame_checked(s,1668)
    original=vertices(dish())
    sys.argv=['plate',str(master),str(dest),'still','--size','2240','--samples','96','--threshold','.013']
    renderopt(s,cli());r=s.render
    for p in variants:
        note=pose(s,original,p,h)
        for n in [225,229]:
            s.camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(str(n)+' '))
            assert int(s.camera.get('Print frame'))==s.frame_current
            z=s.camera.get('Print ratio')
            r.resolution_x=round(2240*min(1.,z));r.resolution_y=round(2240*min(1.,1/z))
            out=dest/(str(n)+'-'+str(note['id'])+'.png')
            r.filepath=str(out)
            then=time.monotonic()
            bpy.ops.render.render(write_still=True)
            note['images'].append(dict(camera=s.camera.name,ev=s.view_settings.exposure,frame=s.frame_current,
              path=out.name,sha256=sha(out),elapsed_s=round(time.monotonic()-then,2)))
            (dest/(str(note['id'])+'.json')).write_text(json.dumps(note,indent=1,ensure_ascii=False)+'\n')
            print('END',out.name,note['images'][-1]['elapsed_s'],flush=True)
if __name__=='__main__':run()
