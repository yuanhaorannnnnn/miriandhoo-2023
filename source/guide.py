"""Store a small human-readable camera register in the master. No scripts."""
def guide():
    lib=next(sc for sc in D.scenes if sc.name.startswith('Stills'))
    for doc in list(D.texts):
        assert not doc.use_module
        if '使用说明' in doc.name:D.texts.remove(doc)
    markers=sorted(walk.timeline_markers,key=lambda m:m.frame)
    prefs=sorted((o for o in s.objects if o.type=='CAMERA' and 'Print frame' in o),key=lambda o:int(o.name.split()[0]))
    page=D.texts.new("00 · 第五版使用说明.txt");page.use_module=False
    def put(line=''):page.write(line+'\n')
    put('MIRIANDHOO     /     DECEMBER 2023')
    put()
    put('起风的时候     第五版')
    put()
    put('打开时是卧室的实体视图，按 F12 渲染。初始镜头在第 %d 帧。'%s['Home frame'])
    put('按小键盘 0 可进出相机取景。默认已隐藏叠加层，Shift + Alt + Z 可切换叠加层。')
    put('使用公制。改动前可先另存。在首选项中启用本机兼容的 Cycles 渲染设备后，可将设备改为 GPU。')
    put('材质、光照和动作都在文件里。无需网络、外部脚本、插件或模拟缓存。')
    put('声音保留在短片文件中。三维母版不含声音。')
    put()
    put('右上角切换三个场景。三者引用同一组网格、材质和灯光。')
    put('  • '+s.name+'    4K，24 fps。镜头之间硬切。')
    put('  • '+walk.name+'    从 146 到海边的 Hawker，含转身与停留。')
    put('  • '+lib.name+'    独立拍照机位。切换场景后，可从时间轴的 View 菜单重新框选场景范围。')
    put()
    put('模型呈现弧形栈桥末端的水屋与岛屿。房号是场景标识。室内尺度、')
    put('餐点、天气顺序和周围建筑有推断，未逐处测绘。')
    put()
    put('短片     帧段 / 镜头')
    for c in cuts:put(f"  {c['begin']:5}–{c['finish']:5}    {c['caption']}")
    put()
    put('Walk     起点帧 / 位置')
    for mark in markers:put(f"  {mark.frame:5}    {mark.name}")
    put()
    put('拍照     到 Stills 场景，输入下列帧号，再选同编号的相机，按 Ctrl + 小键盘 0。')
    put('使用上方第一个编号找机位。相机的自定义属性也显示帧号和比例。')
    put('原始画幅为下列像素尺寸。请按需要调整输出分辨率，尤其是竖幅。')
    put()
    put('    帧号   像素尺寸          机位')
    for o in prefs:
        r=float(o['Print ratio'])
        dim=f"{round(3840*min(1.,r))} × {round(3840*min(1.,1./r))}"
        put(f"    {int(o['Print frame']):4d}   {dim:<15}  {o.name}")
    page.cursor_set(0,character=0)
    for sc in (s,lib,walk):
        sc['Work']='Miriandhoo · December 2023 / Edition 5'
        sc['Edition']=5
        sc['Notes']=page.name
        sc['Site note']='Architectural study. Villa 146 is a scene identifier. Dimensions are approximate.'
        sc['Walk']='One continuous camera on the same geometry, using the Walk scene.'
    for o in D.images:
        if o.source in ('GENERATED','VIEWER'):continue
        assert o.packed_files,('unpacked',o.name)
        # Old packed files can retain their original authoring paths inside
        # the source record. Normalize those references as well as the image
        # path without forcing a reload from the filesystem.
        dst='//packed/'+Path(o.filepath_raw).name
        o.filepath_raw=dst
        for data in o.packed_files:
            if not data.is_property_readonly('filepath'):data.filepath=dst
        assert o.filepath.startswith('//packed/'),o.filepath
    assert not bpy.utils.blend_paths(packed=False)
    assert not D.libraries and not D.movieclips and not D.cache_files
    for scene in D.scenes:
        if scene==s:continue
        scene['Timeline']=('Walk with the camera in real time from 146 to Hawker.'if scene==walk else 'Light, tray and atmosphere reference states for the numbered cameras.')
    print('INFO camera cards',len(prefs),'packed images',sum(bool(i.packed_files)for i in D.images),flush=True)
guide()
