"""Apply the final 240-frame preview and embedded instructions after revision."""
from pathlib import Path
import bpy,hashlib,json
w=Path.cwd()/'.work'
out=w/'compact'
src=w/'Miriandhoo.blend'
dst=out/'Miriandhoo.blend'
out.mkdir(exist_ok=False)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not dst.exists() and sha(src)==json.loads((w/'revision.json').read_text())['master']
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
assert s.frame_current==16219 and s.name.startswith('Film') and s.render.fps==24
assert not bpy.utils.blend_paths(packed=False) and not bpy.data.libraries and not bpy.data.cache_files
assert len([i for i in bpy.data.images if i.packed_files])==47
a,b=16198,16437
s.use_preview_range=True
s.frame_preview_end=b
s.frame_preview_start=a
assert (s.frame_preview_end-s.frame_preview_start+1)/s.render.fps==10
assert (s.frame_start,s.frame_end)==(16001,17814)
s['Preview seconds']=10
t=bpy.data.texts['00 · 第五版使用说明.txt']
notes=t.as_string()
notes=notes.replace('声音保留在短片文件中。三维母版不含声音。','十秒预览     按 Shift + ← 到起点，空格播放。第 16198 到 16437 帧，24 fps，无声。\n按 Alt + P 可在时间轴清除预览范围，其他镜头和步行路线都还在。\n精选图     149 卧室、71 早餐、74 起风、265 林荫沙路、229 Hawker、207 夜色。')
notes=notes.replace('短片     帧段 / 镜头','全部相机动作     帧段 / 镜头')
t.clear();t.write(notes);t.use_module=False
assert '16198' in t.as_string() and all(not text.use_module for text in bpy.data.texts)
for area in bpy.context.screen.areas:
 if area.type=='DOPESHEET_EDITOR':
  r=next(q for q in area.regions if q.type=='WINDOW')
  with bpy.context.temp_override(window=bpy.context.window,area=area,region=r):
   if bpy.ops.anim.scene_range_frame.poll():bpy.ops.anim.scene_range_frame()
bpy.context.view_layer.update()
assert s.camera.name.startswith('When the wind') and s.frame_current==16219
assert not bpy.utils.blend_paths(packed=False)
assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False,check_existing=False)
print('SAVED',dst.stat().st_size,sha(dst),flush=True)
