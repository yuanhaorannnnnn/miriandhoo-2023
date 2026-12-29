"""Apply the final fabricator's change to the signed production scene or a rebuild.
Usage (bpy 4.3): refit.py INPUT.blend FRESH.blend
Only the satin-aluminium canopy above bed 146 is refitted. The edit is
performed in local coordinates. The output is an independent, packed file.
"""
import bpy,bmesh,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
from collections import Counter

src=Path(sys.argv[1]).resolve(strict=True)
out=Path(sys.argv[2]).absolute()
if out.resolve()!=out or out==src or out.exists() or out.is_symlink() or out.suffix!='.blend':
    raise FileExistsError('Choose a fresh, non-linked .blend path')
if out.with_suffix('.json').exists() or out.with_suffix('.json').is_symlink():
    raise FileExistsError('Report already present')
def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
scene=bpy.context.scene
assert scene.frame_current==436 and scene.name=='Miriandhoo · December 2023'
part=scene.objects['146 / Ventilated soffit • beams and track']
mesh=part.data
assert mesh.users==1 and not mesh.shape_keys
assert len([o for o in bpy.data.objects if o.data==mesh])==1
assert all(part.name in s.objects for s in bpy.data.scenes)
satin,=[k for k,m in enumerate(mesh.materials) if m.name.startswith('Satin aluminium')]
assert [m.type for m in part.modifiers]==['BEVEL']
# Keep all ceiling slats, beams and the four hanger wires exactly as built.
def selected(point):
    x,y,z=point
    return .54<x<2.79 and 3.16<y<5.65 and 2.71<z<2.79 and min(abs(z-2.729),abs(z-2.783))<0.00001
def unaffected():
    def stamp(face):
        verts=tuple(tuple(mesh.vertices[i].co) for i in face.vertices)
        # Keep winding and material, tolerate rotation of the starting vertex.
        verts=min(verts[j:]+verts[:j] for j in range(len(verts)))
        return (face.material_index,face.use_smooth,verts)
    return Counter(stamp(p) for p in mesh.polygons if not any(selected(mesh.vertices[i].co) for i in p.vertices))
others=unaffected()
bm=bmesh.new()
bm.from_mesh(mesh)
remove=[v for v in bm.verts if selected(v.co)]
old=set(f for v in remove for f in v.link_faces)
print('BASE',len(bm.verts),len(bm.faces),mesh.name,len(remove),len(old),len(others),flush=True)
assert len(remove)==32 and len(old)==24 and all(f.material_index==satin for f in old)
assert all(v in remove for f in old for v in f.verts)
# The old cap faces coincided over four 32.5 x 36.5 mm rectangles.
bmesh.ops.delete(bm,geom=remove,context='VERTS')
x0,y0,h=1.666,4.406,2.756
w,d,rise,stock=2.201,2.457,.054,.039
def loop(z,shrink):
    u,v=w/2-shrink,d/2-shrink
    return [bm.verts.new((x0+a*u,y0+b*v,z)) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
ob,ib,ot,it=[loop(z,t) for z in (h-rise/2,h+rise/2) for t in (0.,stock)]
rail=[]
for i in range(4):
    j=(i+1)%4
    for verts in [(ob[i],ob[j],ot[j],ot[i]),(ib[i],it[i],it[j],ib[j]),
                  (ot[i],ot[j],it[j],it[i]),(ob[i],ib[i],ib[j],ob[j])]:
        f=bm.faces.new(verts);f.material_index=satin;f.smooth=False
        rail.append(f)
bm.normal_update()
edges={edge for f in rail for edge in f.edges}
assert len(edges)==32 and all(e.is_manifold and e.is_contiguous for e in edges)
volume=sum(f.calc_area()*f.normal.dot(f.calc_center_median())/3 for f in rail)
nominal=(w*d-(w-2*stock)*(d-2*stock))*rise
assert math.isclose(volume,nominal,abs_tol=2.e-6)
assert not any(f for f in rail if f.calc_area()<.001)
bm.to_mesh(mesh);bm.free();mesh.update()
assert not mesh.validate(verbose=True,clean_customdata=False)
assert unaffected()==others
scene.frame_set(436)
# Preserve the workspace saved in the signed scene. Opening should never execute Python.
assert scene.camera.name=='December • moving camera'
assert scene.render.resolution_x==3840 and scene.cycles.device=='CPU'
assert len([p for p in bpy.data.images if p.packed_file])==24
bpy.context.preferences.filepaths.save_version=0
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
report={'production_sha256':sha(src),'editable_sha256':sha(out),'bpy':bpy.app.version_string,'object':part.name,
        'unchanged_faces_same_mesh':sum(others.values()),'other_faces_exact_in_local_coordinates':True,
        'removed':{'solid_sections':4,'vertices':32,'faces':24},
        'added':{'solid_sections':1,'vertices':16,'faces':len(rail),'manifold_edges':len(edges),
                 'outer_m':[w,d,rise],'width_m':stock,'volume_before_bevel_m3':volume,
                 'bevel_requested_m':part.modifiers[0].width},'materials_retained':list(m.name for m in mesh.materials)}
out.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
print('FINISHED',report,flush=True)
