"""Open a native editable viewport. The photo collection is still accessible
in all three scenes. Keep unselected objects out of the timeline by default."""
def set_layout():
    first=s
    plaque=next(a for a in D.scenes if a.name.startswith('Stills'))
    home=int(first['Home frame'])
    first.frame_set(home);first['Home frame']=home
    for sc in (first,plaque,walk):
        for layer in sc.view_layers:
            for ob in layer.objects:
                if ob.select_get(view_layer=layer):
                    ob.select_set(False,view_layer=layer)
            layer.objects.active=sc.camera
            sc.camera.select_set(True,view_layer=layer)
        sc.camera.data.show_passepartout=True
        sc.camera.data.passepartout_alpha=1.
    win=bpy.context.window
    win.scene=first
    bpy.context.view_layer.update()
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.use_local_camera=False
                v.camera=first.camera
                if v.region_3d:
                    v.region_3d.view_perspective='CAMERA'
                    v.region_3d.view_camera_zoom=24.4
                    v.region_3d.view_camera_offset=(0.,0.)
                v.show_gizmo=False;v.show_region_toolbar=False;v.show_region_ui=False
                v.overlay.show_overlays=False
                v.clip_start=.018;v.clip_end=14000.
                sh=v.shading
                sh.type='SOLID';sh.light='STUDIO';sh.studio_light='paint.sl'
                sh.color_type='MATERIAL';sh.show_specular_highlight=True
                sh.show_cavity=True;sh.cavity_type='WORLD'
                sh.cavity_ridge_factor=.511;sh.cavity_valley_factor=.724
            if area.type=='DOPESHEET_EDITOR' and screen==win.screen:
                space=area.spaces.active
                space.dopesheet.show_only_selected=True
                r=next(i for i in area.regions if i.type=='WINDOW')
                with bpy.context.temp_override(window=win,area=area,region=r):
                    assert bpy.ops.anim.scene_range_frame.poll()
                    print('INFO scene fit',bpy.ops.anim.scene_range_frame(),r.width,r.height,flush=True)
    # Edit-safe default, with the moving camera selected and overlays hidden.
    for o in D.cameras:
        o.show_passepartout=True;o.passepartout_alpha=1.
    print('INFO first view',win.workspace.name,first.name,first.frame_current,bpy.context.view_layer.objects.active.name,flush=True)
set_layout()
