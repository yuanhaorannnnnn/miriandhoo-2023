"""Read-only numerical comparison of two builds without serializing Blender's
process-local file data. Explicit coverage in the report. No pixel claims."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys
MASTER,REBUILD,OUT=map(Path,sys.argv[1:4])
def digest(path):
    with path.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def push(h,line):
    h.update(json.dumps(line,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    h.update(b'\n')
def array(h,items,key,dims,code='f'):
    a=np.empty(len(items)*dims,dtype=code)
    items.foreach_get(key,a)
    push(h,[key,dims,code,len(items)])
    h.update(memoryview(a))
def geometry(me):
    h=hashlib.sha256()
    push(h,[me.name,[m.name if m else None for m in me.materials]])
    array(h,me.vertices,'co',3)
    array(h,me.loops,'vertex_index',1,'i')
    array(h,me.polygons,'loop_start',1,'i')
    array(h,me.polygons,'material_index',1,'i')
    array(h,me.polygons,'use_smooth',1,'?')
    for attr in sorted(me.attributes,key=lambda a:a.name):
        if attr.name.startswith('.') or attr.name in ('position','material_index'):continue
        push(h,[attr.name,attr.domain,attr.data_type])
        spec={'FLOAT':('value',1,'f'),'FLOAT2':('vector',2,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT_COLOR':('color',4,'f'),'BYTE_COLOR':('color',4,'f'),'INT':('value',1,'i'),'BOOLEAN':('value',1,'?')}.get(attr.data_type)
        if spec:array(h,attr.data,*spec)
    if me.shape_keys:
        for k in me.shape_keys.key_blocks:
            push(h,[k.name,k.slider_min,k.slider_max])
            array(h,k.data,'co',3)
    return h.hexdigest()
def numeric(d):
    if isinstance(d,(int,str,bool,float))or d is None:return d
    if hasattr(d,'name'):return d.name
    return list(d)
def shader(tree):
    h=hashlib.sha256()
    for node in sorted(tree.nodes,key=lambda v:v.name):
        attrs=['operation','blend_type','interpolation_type','data_type','distribution','extension','rotation_type','attribute_name','vector_type','noise_dimensions','image','node_tree','uv_map']
        push(h,[node.name,node.bl_idname,node.mute,[(key,numeric(getattr(node,key)))for key in attrs if hasattr(node,key)]])
        for k in [*node.inputs,*node.outputs]:
            if not k.is_linked and hasattr(k,'default_value'):push(h,[k.identifier,numeric(k.default_value)])
            if k.is_output and node.type in ('VALUE','RGB'):push(h,[k.identifier,numeric(k.default_value)])
        if hasattr(node,'color_ramp'):
            ramp=node.color_ramp;push(h,[ramp.interpolation,[(j.position,list(j.color))for j in ramp.elements]])
    push(h,sorted((k.from_node.name,k.from_socket.identifier,k.to_node.name,k.to_socket.identifier)for k in tree.links))
    return h.hexdigest()
def motion(act):
    h=hashlib.sha256()
    for f in sorted(act.fcurves,key=lambda x:(x.data_path,x.array_index)):
        push(h,[f.data_path,f.array_index,f.extrapolation,[m.type for m in f.modifiers]])
        for attr in ['co','handle_left','handle_right']:
            array(h,f.keyframe_points,attr,2)
        push(h,[k.interpolation for k in f.keyframe_points])
    return h.hexdigest()
def instances(o):
    h=hashlib.sha256()
    push(h,[o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,
        o.instance_collection.name if o.instance_collection else None,
        [list(row)for row in o.matrix_world],o.hide_render])
    return h.hexdigest()
def compute(file):
    bpy.ops.wm.open_mainfile(filepath=str(file.resolve()),load_ui=False,use_scripts=False)
    bpy.context.evaluated_depsgraph_get()
    d=bpy.data;result={}
    for key,func,items in [('mesh',geometry,d.meshes),('pose',instances,d.objects),('animation',motion,d.actions),
        ('shaders',shader,[m.node_tree for m in d.materials if m.node_tree and m.use_nodes])]:
        if key=='shaders':
            table={o.name:shader(o.node_tree)for o in d.materials if o.node_tree and o.use_nodes}
            table.update({'world / '+o.name:shader(o.node_tree)for o in d.worlds if o.node_tree and o.use_nodes})
            table.update({'group / '+o.name:shader(o)for o in d.node_groups if o.type=='SHADER'})
        else:table={o.name:func(o)for o in items}
        print(key,len(table),flush=True)
        result[key]=table
    return result
def aggregate(a):
    h=hashlib.sha256();push(h,sorted(a.items()));return h.hexdigest()
a=compute(MASTER);b=compute(REBUILD)
out=dict(published=digest(MASTER),rebuilt=digest(REBUILD),items={})
for k,p in a.items():
    q=b[k];errs=sorted(x for x in set(p)|set(q) if p.get(x)!=q.get(x))
    out['items'][k]=dict(n=len(p),digest=aggregate(p),second=aggregate(q),differences=errs)
    print('COMPARE',k,len(p),len(errs),errs[:5],flush=True)
OUT.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
