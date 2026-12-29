"""Fit imported rigid objects to the revised site grid without scaling furnishings."""
def align_old_scene():
    prev=T(a=radians(-18))
    def oldloc(u,v,z,a):return prev@T(.703*(u-530),.703*(250-v),z,a)
    anchors=[
        (H,oldloc(900,77,2.2,radians(-113))),
        (K,oldloc(326,305,1.966,pi)),
        (P,oldloc(379,309,1.835,pi)),
    ]
    corrections=[a@b.inverted() for a,b in anchors]
    for tag in ['02','04','08','09','10','11','12','13','14','15']:
        for o in list(oldgroup(tag).objects):
            n=o.name[:2]
            old=o.matrix_world.copy()
            i=None
            if tag in ['04','02'] or o.name.startswith("146") or (o.type=='CAMERA' and n in ['17','21','22','23','25','26','27','29','30'] and n!='29'):i=0
            if tag=='09' or o.name.startswith('Hawker') or (o.type=='CAMERA' and n in ['20','28','29']):i=1
            if n=='15' and o.type=="CAMERA":i=2
            if i is not None:
                o.matrix_world=corrections[i]@old
            else:
                v=prev.inverted()@old
                x,y,z=v.translation
                v.translation=V((x*S/.703,y*S/.703,z*S/.703 if o.type=='CAMERA' and z>17 else z))
                o.matrix_world=N@v
    remove('08',('Landing',))
    bpy.context.view_layer.update()
align_old_scene()
