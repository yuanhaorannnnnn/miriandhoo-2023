"""Very light trade wind. Geometry moves relative to anchored stems and tracks.
The camera moves independently of the wind and the sea.
"""
def flexure(o,position,modes):
    if o.data.shape_keys is not None:return
    o.shape_key_add(name="Still",from_mix=False)
    for i,(duration,delta,phase) in enumerate(modes):
        k=o.shape_key_add(name="Air / "+str(i+1),from_mix=False)
        k.data.foreach_set("co",(position+delta).astype("f").ravel())
        periodic(k,duration,phase)
def vertices_of(obj):
    coords=np.empty((len(obj.data.vertices),3),dtype="f")
    obj.data.vertices.foreach_get('co',coords.ravel())
    return coords
def trade_wind():
    used=set();rand=random.Random(110127)
    for o in list(s.objects):
        if o.type!='MESH' or o.data in used:continue
        n=o.data.name
        if not n.startswith(('Coconut / ','Littoral shrub / ','Screw pine / ','Calophyllum / ','Hawker / Terminalia branch','146 / Twin-track sheers','Table 11 / Candle in amber glass')):continue
        used.add(o.data)
        points=vertices_of(o)
        x,y,z=points.T
        phase=rand.uniform(-pi,pi)
        if n.startswith("146 /"):
            # A 3 cm ripple on the free hem. The upper rail and pleats stay fixed.
            fade=(1.-ss(.015,2.817,z))**1.17
            d1=fade*np.cos(7*x+3.785*z)*.022
            d2=fade*np.sin(5*x+1.917*z)*.013
            flexure(o,points,[(123,np.stack([.27*d1,d1,.17*d2],1),.0),(143,np.stack([-.546*d2,d2,.213*d1],1),1.214)])
        elif n.startswith("Table 11"):
            u=ss(.1244,.15,z)*ss(.031,.008,np.hypot(x,y))
            flexure(o,points,[(23,np.stack([.0025*u,.0027*u,-.0021*u],1),.21),(11,np.stack([-.0016*u,.00063*u,.0024*u],1),.911)])
        else:
            palm=n.startswith('Coconut / ')
            shrub=n.startswith(('Screw pine','Littoral shrub','Hawker / Terminalia'))
            scale=(.064 if palm else .0087 if shrub else .026)
            t=ss(np.min(z),np.max(z),z)
            f=scale*t**2
            w=phase-1.486
            phase0=x*.54+y*.822+z*.31+phase
            dr=np.cos(phase0)*f
            leaf=np.sin(x*2+y*3+z*4+phase)*f*.166
            modes=[(rand.randrange(141,226),np.stack([f*cos(w),f*sin(w),dr*.538],1),phase),
                   (rand.randrange(64,127),np.stack([dr*.427,dr*.351,dr*.521],1),2*phase+.412),
                   (rand.randrange(38,66),np.stack([leaf*.612,-leaf*.472,leaf*.701],1),phase+.39)]
            flexure(o,points,modes)
trade_wind()


def wind_instances():
    # Cycles must see each moving canopy just once. With direct shape keys on
    # thousands of linked mesh objects it would bake a distinct BVH for every tree.
    # Collection instances retain the same native animated plant and local origin.
    groups={};old=[]
    for ob in list(s.objects):
        if ob.type!='MESH' or not ob.data.shape_keys:continue
        src=ob.data
        if not src.name.startswith(('Coconut / ','Littoral shrub / ','Screw pine / ','Calophyllum / ')):continue
        if src not in groups:
            col=bpy.data.collections.new('Nursery / '+src.name)
            proto=bpy.data.objects.new('Living tree / '+src.name,src)
            col.objects.link(proto)
            groups[src]=col
        stem=bpy.data.objects.new('Plant / '+ob.name,None)
        for target in ob.users_collection:target.objects.link(stem)
        stem.empty_display_type='PLAIN_AXES'
        stem.empty_display_size=.08
        stem.instance_type='COLLECTION'
        stem.instance_collection=groups[src]
        stem.matrix_world=ob.matrix_world.copy()
        stem.hide_render=ob.hide_render
        stem.hide_viewport=ob.hide_viewport
        old.append(ob)
    if old:bpy.data.batch_remove(ids=old)
    bpy.context.view_layer.update()
    print('Animated nursery',len(groups),'plants',len(old),flush=True)
wind_instances()

