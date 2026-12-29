"""Read native exposure and evaluate scene switching, starting from a cold load.
Validate the original datablock used by the writer AND the dependency graph.
Compare all still light states with the corresponding active Blender scene."""
from pathlib import Path
import bpy,sys,json,hashlib
from device import frame_checked
master,plan,save=map(Path,sys.argv[1:4])
book=json.loads(plan.read_text())
bpy.ops.wm.open_mainfile(filepath=str(master.resolve(strict=True)),load_ui=False,use_scripts=False)
def target(s):
    return s.animation_data.action.fcurves.find('view_settings.exposure')
def record(s,tag):
    f=s.frame_current
    fc=target(s);ev=fc.evaluate(f)
    vals=[ev,s.view_settings.exposure]
    if tag!='stored':
        eg=bpy.context.evaluated_depsgraph_get()
        vals.append(s.evaluated_get(eg).view_settings.exposure)
    diff=max(vals)-min(vals)
    assert diff<.00002,(s.name,tag,f,vals)
    return {'frame':f,'expected':round(ev,6),'original':round(vals[1],6),'max_error':round(diff,8),'state':tag}
scenes=bpy.data.scenes
states={s.name:[record(s,'stored')]for s in scenes}
for name in (book['library'],book['film_scene'],book['walk']['scene'],book['library']):
    scene=scenes[name];bpy.context.window.scene=scene
    bpy.context.evaluated_depsgraph_get()
    frames=[scene.frame_current]
    if name==book['library']:
        frames+=list(dict.fromkeys([986,1525,1668,1287,2113,1364,436,986]+[p['frame']for p in book['prints']]))
    elif name==book['film_scene']:
        frames+=[p['event']for p in book['cuts']]
    else:frames+=[m[1]for m in book['walk']['stops']]
    for k in frames:
        frame_checked(scene,k)
        states[name].append(record(scene,'active'))
    print('READBACK',name,len(frames),flush=True)
with master.open('rb')as f:identity=hashlib.file_digest(f,'sha256').hexdigest()
save.write_text(json.dumps(dict(master=identity,stills=len(book['prints']),unique_states=len(set(r['frame']for r in book['prints'])),scenes=states),ensure_ascii=False,indent=1)+'\n')
