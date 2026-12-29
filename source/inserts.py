"""Optional subassemblies used in the last shooting state. They reference
explicit build inputs, never a reference photograph, add-on or external cache."""
from pathlib import Path
import hashlib,json,numpy as np
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def arrays(x):return hashlib.sha256(x.tobytes()).hexdigest()
def carved(folder,old,proposal):
    f=folder/'carving.json'
    if proposal['original']==arrays(old):return old,None
    head=read(f);src=folder/'platter.npz'
    assert head['input']==arrays(old) and head['cache']==sha(src)
    assert head['generator']==sha(Path(__file__).with_name('satay_cut.py'))
    x=np.load(src,allow_pickle=False)['positions']
    assert x.shape==old.shape and x.dtype==old.dtype==np.dtype('f')
    assert np.isfinite(x).all()and arrays(x)==head['geometry']==proposal['original']
    assert np.array_equal(x[:8432],old[:8432]) # vessel, enamel and banana leaf
    assert np.max(np.linalg.norm(x-old,axis=1))<.125
    return x,dict(input=head['input'],base=arrays(x),config=sha(f),cache=sha(src),vertices=len(x),fixed=8432)
def apply_shore(folder):
    config=folder/'shore.json'
    if not config.exists():return None
    import bpy
    from waterline import apply_beach
    setup=read(config);scan=folder.parent/'assets/sand-step.png'
    assert sha(scan)==setup['scan']
    data,mix=apply_beach(scan)
    assert data['attribute_sha']==setup['attribute_sha'] and data['script']==setup['script']
    assert 0.<setup['strength']<=1.
    mix.default_value=setup['strength']
    data.update(strength=mix.default_value,config=sha(config),mesh=bpy.data.objects['Island / Beach and paths'].data.name)
    return data

def inspect_shore():
    import bpy
    from on_plate import sha
    me=bpy.data.objects['Island / Beach and paths'].data
    fields={}
    def field(tags,items,k,n,t):
        v=np.empty(len(items)*n,dtype=t)
        items.foreach_get(k,v)
        fields[tags]=arrays(v)
    field('xyz',me.vertices,'co',3,'f')
    field('topology',me.loops,'vertex_index',1,'i')
    field('polygons',me.polygons,'loop_start',1,'i')
    for a in me.attributes:
        if a.name.startswith('.')or a.name=='position':continue
        options={'FLOAT_VECTOR':('vector',3,'f'),'INT':('value',1,'i'),'FLOAT_COLOR':('color',4,'f'),
                 'FLOAT':('value',1,'f'),'FLOAT2':('vector',2,'f'),'BOOLEAN':('value',1,'?'),'BYTE_COLOR':('color',4,'f')}
        assert a.data_type in options,(a.name,a.data_type)
        field(a.name,a.data,*options[a.data_type])
    return dict(mesh=me.name,fields=fields)
