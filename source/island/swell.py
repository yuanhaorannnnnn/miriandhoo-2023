"""Surface heave, phase and current. Reference to gravity-wave dispersion is
for the motion of the small waves, not a model of local sea conditions.
The basis and quadrature modes are native editable shape keys.
"""
def periodic(key,period,phase):
    # Repeating Hermite samples with continuous velocity at the seam.
    key.slider_min=-1.
    key.slider_max=1.
    width=period/18.
    for k in range(19):
        t=k*width
        key.value=cos(t*tau/period-phase)
        key.keyframe_insert('value',frame=1.+t)
    keys=key.id_data
    fc=keys.animation_data.action.fcurves.find(key.path_from_id("value"))
    for k in fc.keyframe_points:
        u=width/3.
        diff=-tau/period*sin((k.co[0]-1.)*tau/period-phase)
        k.interpolation='BEZIER';k.handle_left_type='FREE';k.handle_right_type='FREE'
        k.handle_left=(k.co[0]-u,k.co[1]-diff*u)
        k.handle_right=(k.co[0]+u,k.co[1]+diff*u)
    fc.modifiers.new('CYCLES')
    fc.update()
def superpose(o,x,y,h,bands):
    o.shape_key_add(name='Mean level',from_mix=False)
    co=np.stack((x,y,h),axis=-1).astype('f')
    for j,(frames,u,v) in enumerate(bands):
        for k,dz in enumerate((u,v)):
            key=o.shape_key_add(name=f'Swell {j+1} / {"Sine" if k else "Cosine"}',from_mix=False)
            co[:,:,2]=h+dz
            key.data.foreach_set('co',co.ravel())
            periodic(key,frames,(pi/2 if k else 0.))
    return o
def sea_motion(sea):
    # Coarse world skirt and increased resolution across the house reef.
    ext=np.geomspace(1.27,1779.,64).astype('f')
    xx=np.r_[-11700,-702.-ext[::-1],np.linspace(-702.,702.,1363),702.+ext,11700].astype('f')
    yy=np.r_[-11700,-486.-ext[::-1],np.linspace(-486.,486.,942),486.+ext,11700].astype('f')
    x,y=np.meshgrid(xx,yy)
    height=-.00000007848*(x*x+y*y)
    amplitude=(.411+.921*ss(84.,168.,abs(y-.106*x)+np.abs(x)*.23))*(1-ss(782.,1934.,abs(x)))*(1-ss(673.,1653.,abs(y)))
    generator=np.random.default_rng(337699)
    bands=[]
    for startwl,stopwl in [(0,5),(5,10),(10,16),(16,22)]:
        c=np.zeros_like(x);d=np.zeros_like(x)
        middle=2.476*1.175**((startwl+stopwl-1)*.5)
        for j in range(startwl,stopwl):
            a=generator.normal(.676,.56)
            wl=2.476*1.175**j
            phi=(x*cos(a)+y*sin(a))*(tau/wl)+generator.random()*tau
            size=.00576*wl**.456
            c+=size*np.cos(phi);d+=size*np.sin(phi)
        bands.append((round(24*sqrt(tau*middle/9.81)),amplitude*c,amplitude*d))
    o=numeric_surface('Water • open shelf',N,x,y,height,sea)
    return superpose(o,x,y,height,bands)
def basin(name,B,bounds,level0,material,amplitude,nx,ny,heading=0.1):
    x,y=np.meshgrid(np.linspace(bounds[0],bounds[1],nx,dtype='f'),np.linspace(bounds[2],bounds[3],ny,dtype='f'))
    h=level0+np.zeros_like(x)
    bands=[]
    for j,(wl,angle) in enumerate(((1.57,heading),(.661,heading+1.317),(.293,heading+2.457))):
        phi=(x*cos(angle)+y*sin(angle))*tau/wl
        phi+=np.sin(x*3.133+y*1.67)*.427
        r=amplitude*(.668**j)
        bands.append((round(24*sqrt(tau*wl/9.81)),np.cos(phi)*r,np.sin(phi)*r))
    o=numeric_surface(name,B,x,y,h,material)
    return superpose(o,x,y,h,bands)

