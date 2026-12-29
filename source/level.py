"""Local surface response in the sheltered pool. Dimensioned to a 35 mm strip.
Capillary rise, broken surface reflections at the lip and scattered drops."""
def signed_profile(x,y,dx,dy,r):
    u=abs(x)-dx+r;v=abs(y)-dy+r
    return np.sqrt(np.maximum(0,u)**2+np.maximum(0,v)**2)+np.minimum(0,np.maximum(u,v))-r
def resolve(shift=0.,level=-.023):
    o=O('146 / Ripple')
    # Smooth spacing change towards narrow pool features.
    x=np.concatenate([np.linspace(-.645,-.574,17,endpoint=False),np.linspace(-.574,.085,62,endpoint=False),
                      np.linspace(.085,.216,99,endpoint=False),np.linspace(.216,2.7,154,endpoint=False),
                      np.linspace(2.7,7.642,171,endpoint=False),np.linspace(7.642,7.705,15)]).astype('f')
    y=np.concatenate([np.linspace(10.348+shift,10.426+shift,17,endpoint=False),np.linspace(10.426+shift,11.355,67,endpoint=False),
                      np.linspace(11.355,11.479,87,endpoint=False),np.linspace(11.479,11.904+shift,43,endpoint=False),
                      np.linspace(11.904+shift,11.988+shift,24)]).astype('f')
    x,y=np.meshgrid(x,y)
    # Solve the centreline at this water level from the steel mesh itself.
    steel=O('146 / Pool rail')
    v=verts_of(steel.data);sec=v[:(1+11*20)*24].reshape((-1,24,3)).mean(1)
    xx=np.interp(level,sec[111:,2][::-1],sec[111:,0][::-1])
    d=signed_profile(x-xx,y-11.415,.0096,.0176,.0023)
    shore=np.minimum(x+.645,np.minimum(7.705-x,y-10.348-shift))
    z=level+.00325*np.exp(-165*np.maximum(0,d))+.00254*np.exp(-178*np.maximum(0,shore))+.00041*np.sin(x*31.42)*ramp(y-shift,11.827,11.984)
    w=ramp(y-shift,11.988,11.857)*(.31+.69*ramp(d,-.003,.033))
    ref=M('Infinity • pool')
    me=rectmesh('146 / Ripple • millimetre return',x,y,z,ref)
    replace_mesh(o,me);o.shape_key_add(name='Contact level')
    p=np.stack((x,y,z),axis=2).astype('f')
    # Weak divergent wake around the post, two longer swells, a return off the wall.
    for i,(wl,angle,amp) in enumerate([(1.264,1.31,.0024),(.437,-2.493,.00181),(.317,1.61,.00135),(.148,.42,.00067),(.091,0,.000396)]):
        phase=tau*(x*cos(angle)+y*sin(angle))/wl+.42*np.cos(x*5.176+.44*i)*np.sin(y*6.469-i*3)
        rad=np.hypot(x-xx,y-11.415)
        if i==4:phase=rad*tau/wl
        q=amp*w*(np.exp(-rad*6.327) if i==4 else 1.)
        for j in range(2):
            key=o.shape_key_add(name='Pool %d / %d'%(i+1,j+1),from_mix=False)
            p[:,:,2]=z+q*np.cos(phase-j*pi/2)
            key.data.foreach_set('co',p.ravel())
            cycle_values(key,sqrt(2*pi*wl/9.81)*24,j*pi/2)
    for other in list(D.objects):
        if ' / Ripple • infinity' in other.name and other!=o:replace_mesh(other,me)
    assert me.users==29,(me.users,me.name)
    print('INFO bar at water',xx,flush=True)
