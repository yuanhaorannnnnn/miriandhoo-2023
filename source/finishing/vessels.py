"""Adjust four inside profiles in the floating basket without changing the liquid or the visible outside.
Usage with bpy 4.3: vessels.py PREVIOUS.blend FRESH.blend
Works on the canopy repair or an independently reconstructed equivalent.
Coordinates and the interface separation are in local metres.
"""
import sys,math,json,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=Path(sys.argv[1]).resolve(strict=True)
dest=Path(sys.argv[2]).absolute()
assert __debug__ and dest.suffix=='.blend' and dest.resolve()==dest
log=dest.with_suffix('.json')
if any(q.exists() or q.is_symlink() for q in [dest,log]):raise FileExistsError(dest)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)
s=bpy.context.scene
ob=s.objects['Floating basket / Two lattes, juices, condiments']
m=ob.data
assert s.frame_current==436 and m.users==1 and not ob.modifiers and not m.shape_keys
assert ob.parent.name=='146 • Floating breakfast' and all(ob.name in a.objects for a in bpy.data.scenes)
assert all(n==v for n,v in zip(ob.scale,(1.,1.,1.)))
ix,=[k for k,a in enumerate(m.materials) if a.name=='Crystal • thick foot']
def state():
    coords=np.empty(len(m.vertices)*3,dtype=np.float32)
    m.vertices.foreach_get('co',coords)
    ptr=np.empty(len(m.loops),dtype=np.int32)
    m.loops.foreach_get('vertex_index',ptr)
    material=np.empty(len(m.polygons),dtype=np.int32)
    m.polygons.foreach_get('material_index',material)
    lengths=np.empty(len(m.polygons),dtype=np.int32)
    m.polygons.foreach_get('loop_total',lengths)
    return coords.reshape(-1,3),ptr,material,lengths
before,edges,mats,lengths=state()
optic=np.zeros(len(m.vertices),bool)
optic[edges[np.repeat(mats==ix,lengths)]]=True
nonopt=np.zeros(len(m.vertices),bool)
nonopt[edges[np.repeat(mats!=ix,lengths)]]=True
assert not np.any(optic&nonopt)
# Inside faces used to coincide with the drinks to within a few microns.
# Keep a sub-millimetre numerical clearance. Retain feet, handles, outside profile,
# menisci, air bubbles, ice-cold droplets, contents and all parents and actions.
orange=[(.0,.009,0.,.00825),(.028,.010,.02966,.00921),(.0318,.013,.03231,.01294),
        (.0323,.089,.03276,.089),(.0327,.091,.03292,.091)]
milk=[(.0,.015,0.,.01444),(.020,.016,.02073,.01552),(.023,.027,.02383,.02677),
      (.032,.110,.03288,.10994),(.035,.144,.03643,.144),(.036,.154,.03696,.154)]
drinks={
 'orange':[(0.,.010),(.029,.01),(.0318,.013),(.0322,.072),(.0318,.073)],
 'coffee':[(0.,.016),(.020,.016),(.023,.027),(.032,.110),(.0344,.136),(.0356,.144),(.0332,.148)]}
changes=[];used=set()
for name,x,y,count,rings in [('orange',-.056,.059,56,orange),('melon',.056,.059,56,orange),
                             ('left latte',-.326,.021,58,milk),('right latte',.326,.021,58,milk)]:
    z0=.079
    dx=before[:,0].astype(float)-x;dy=before[:,1].astype(float)-y
    radius=np.hypot(dx,dy)
    for r,z,target,h in rings:
        ids=np.flatnonzero(optic & (np.abs(radius-r)<.0000002) & (np.abs(before[:,2]-z-z0)<.0000002))
        print('RING',name,r,z,len(ids),target,h,flush=True)
        assert len(ids)==count and not used.intersection(ids)
        used.update(ids.tolist())
        for i in ids:
            a=target/radius[i] if r>0 else 0.
            m.vertices[int(i)].co=(x+dx[i]*a,y+dy[i]*a,z0+h)
        changes.append(dict(tumbler=name,n=count,source_rz_m=[r,z],revised_rz_m=[target,h]))
m.update()
after,links,props,lens=state()
assert np.array_equal(edges,links) and np.array_equal(mats,props) and np.array_equal(lens,lengths)
assert set(np.where(np.any(before!=after,axis=1))[0])==used
assert len(used)==2*56*5+2*58*6
assert np.array_equal(before[nonopt],after[nonopt])
def gap(inner,liquid,old,sides):
    # Conservative annulus bound for faceted walls, irrespective of facet index.
    samples=np.linspace(liquid[2][1],liquid[-1][1],401)
    r=np.interp(samples,*zip(*[(p[1 if old else 3],p[0 if old else 2]) for p in inner]))
    q=np.interp(samples,*zip(*[(p[1],p[0]) for p in liquid]))
    return round(float(np.min(r*math.cos(math.pi/sides)-q)*1000),5)
bounds={}
for name,rings,n in [('orange',orange,56),('coffee',milk,58)]:
    value=gap(rings,drinks[name],False,n)
    assert value>.35
    bounds[name]=dict(wall_lower_bound_mm=value,previous_bound_mm=gap(rings,drinks[name],True,n))
assert len([p for p in bpy.data.images if p.packed_file])==24
assert s.render.resolution_x==3840 and s.cycles.device=='CPU' and s.camera.name=='December • moving camera'
assert all(m.name in bpy.data.meshes for m in [ob.data])
s.frame_set(436)
dest.parent.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
report=dict(source=sha(source),master=sha(dest),version=bpy.app.version_string,object=ob.name,
            mesh=m.name,vertices=len(m.vertices),changed_vertices=len(used),rings=changes,
            other_vertices_exact=True,polygons_materials_unchanged=True,liquid_vertices_exact=True,
            movement_mm_max=round(float(np.linalg.norm(after-before,axis=1).max()*1000),6),
            bound_scope='Conservative radial clearance from z=13 to 73 mm for either juice and 27 to 148 mm for latte body. Excludes droplets, foam bubbles, feet, and curved bases.',profile_bounds=bounds)
with log.open('x')as f:json.dump(report,f,indent=2,ensure_ascii=False);f.write('\n')
print('DONE',report['master'],bounds,flush=True)

