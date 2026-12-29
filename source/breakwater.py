"""The break belongs to the water surface, not a separate piece of scenery.
Longer waves come in over two curved knuckles. Wash fades through the deeper cut.
"""
import sea_state as state
part("keywave")
def bank():
    files=WORK/'sea'
    if not (files/'grid.npz').is_file():state.bake(files)
    x,y,z,current,_=list(np.load(files/'grid.npz').values())
    o=O('Water • open shelf')
    water=M('Open lagoon • capillary waves')
    replace_mesh(o,rectmesh('Shelf • nonuniform sampling',x,y,z,water))
    o.matrix_world=H0
    attr(o.data,'Knuckle',current)
    o.shape_key_add(name='Datum')
    coords=np.stack([x,y,z],axis=-1)
    for p in sorted(files.glob('* m.npz')):
        c,d,sec=list(np.load(p).values())
        if p.stem[:4] in ('4.93','8.82','15.1'):
            # A short quadrature history of the incoming train at each point.
            attr(o.data,'Crest '+p.stem,np.stack((c,d,np.zeros_like(c)),axis=-1),'FLOAT_VECTOR')
        for i,field in enumerate((c,d)):
            key=o.shape_key_add(name=p.stem+(' • sin' if i else ' • cos'),from_mix=False)
            coords[:,:,2]=z+field*(.637+.36*current)
            key.data.foreach_set('co',coords.ravel())
            cycle_values(key,float(sec)*24,i*pi/2.)
    for ob in list(D.objects):
        if ob.name.startswith('Reef / Roller '):drop(ob)
    print('INFO reconstructed surface',coords.shape,flush=True)
def stone():
    """Widen the fore reef to the new rim, keeping existing piled structures."""
    o=O('Coral shoal • bathymetry');me=o.data
    pts=verts_of(me)
    X=np.array(H0.inverted()@o.matrix_world,'f')
    x=pts[:,0]*X[0,0]+pts[:,1]*X[0,1]+X[0,3]
    y=pts[:,0]*X[1,0]+pts[:,1]*X[1,1]+X[1,3]
    p=me.color_attributes['Seafloor'];c=np.empty((len(pts),4),'f')
    p.data.foreach_get('color',c.ravel())
    choose=(x>-110)&(x<240)&(y>-3)&(y<222)
    x=x[choose];y=y[choose];w=c[choose]
    rim=state.rim(x);delta=y-rim
    g=state.range_of_water(x,y)
    froth=state.crossing(x,y)
    n=state.noise2
    a=n(x,y,5.31,511,4.19);b=n(x,y,2.34,814);f=n(x,y,1.107,719)
    edge=delta+1.35*a+.742*b+1.04*f
    shoal=np.exp(-(edge/7.741)**2)*froth
    z=-2.71+.261*a+.164*b+.114*f+1.53*shoal+.44*ramp(y,31,98)
    z=np.minimum(z,-.53)
    z-=ramp(edge,.538,54.)*21.44
    mask=g*ramp(y,43,57)
    pts[choose,2]=lerp(pts[choose,2],z,mask)
    water0=ramp(y,3,16)*ramp(x,-63,-14)*ramp(x,158,75)*ramp(y,203,147)
    k=n(x,y,10.92,4)+.34*n(x,y,2.53,510)
    # Coral outcrops, ribbons of pale channels and the final sandy drop-off.
    val=(.53*a+.76*b+1.017*f+.426*k)
    strip=ramp(val,-.558,-1.86)
    toes=ramp(edge,-.9,5.2)*ramp(edge,23.,7.)
    deep=ramp(edge,5.17,29)
    fill=np.clip(strip+toes*.422,0,1)*(1-deep)
    pale=np.array([.066,.575,.577],'f')
    dark=np.array([.0084,.079,.084],'f')
    alt=lerp(dark,pale,fill[:,None])*(1.+.297*f[:,None]+.161*a[:,None]).clip(.45,1.42)
    alt=lerp(alt,np.array([.0031,.022,.058],'f'),deep[:,None])
    w[:,:3]=lerp(w[:,:3],alt,(.676*water0+.324*mask)[:,None])
    w[:,3]=lerp(w[:,3],ramp(edge,48.,18.),mask)
    c[choose]=w
    p.data.foreach_set('color',c.ravel());me.vertices.foreach_set('co',pts.ravel());me.update()
def spindrift():
    g=Net(M('Open lagoon • capillary waves'),-2200,-5060,7)
    top=g.attr('Knuckle')
    p=g.new('TexCoord',object=water_at).outputs['Object']
    x,y,z=g.split(p)
    t=g.elapsed('Wind / time')
    wash=g.va(p,g.vs((-.17,1.116,.16),t))
    a=g.noise(g.vx(wash,(1.72,.773,3.1)),1,4.,.67,.457)
    b=g.noise(wash,11.437,4.761,.624,.381)
    chop=connect_field(g,ocean_waves,p)[3]
    score=g.add(g.mad(z,1.551,g.mul(top,.731)),g.add(g.mul(chop,.851),g.add(g.mad(a,.886,-.441),g.mad(b,1.06,-.52))))
    bubbles=g.map(score,.644,1.037,0,1,'SMOOTHSTEP','Wash / exposure')
    h=g.map(b,.154,.707,.532,1.)
    # Integrate residual white water over roughly the last second. A passing
    # crest leaves patches, then filaments, before the darker surface returns.
    g.start(-3930,-8830,6)
    fc=[]
    for band in ('4.93 m','8.82 m','15.12 m'):
        uv=g.attr('Crest '+band,'Vector')
        sec=float(np.load(WORK/'sea'/(band+'.npz'))['arr_2'])
        ang=g.mul(t,tau/sec)
        fc.append((uv,ang,tau/sec))
    residual=0.
    for age,decay in ((.317,.785),(.692,.523),(1.196,.176)):
        old=0.
        for uv,now,w0 in fc:
            then=g.add(now,-age*w0)
            old=g.add(old,g.vd(uv,g.xyz(g.math('COSINE',then),g.math('SINE',then),0.)))
        glow=g.map(g.add(g.mul(top,.524),g.add(old,g.mad(a,.51,-.239))),.473,.808)
        residual=g.math('MAXIMUM',residual,g.mul(glow,decay))
    filaments=g.map(b,.356,.662,.209,.919)
    drift=g.mul(residual,filaments)
    w=g.mul(g.map(top,.032,.218),g.math('MAXIMUM',g.mul(bubbles,h),drift))
    g.start(460,-4920,5)
    foam=g.new('BsdfPrincipled','Air and brine')
    wire(foam,'Base Color',g.ramp(a,[(.183,'5ba5a3'),(.396,'bbe1df'),(.593,'f6faf7'),(.805,'ffffff')]))
    wire(foam,'Roughness',.4);wire(foam,'Normal',g.bump(b,.034,.57))
    wire(foam,'Emission Color',(.827,.98,1.))
    m=M('Wash / bubbles')
    f=m.node_tree.animation_data.action.fcurves.find(bsdf(m).inputs['Emission Strength'].path_from_id('default_value'))
    keyed(foam.inputs['Emission Strength'],[(p.co[0],p.co[1]*1.331) for p in f.keyframe_points])
    switch=g.nodes['Mix Shader.001']
    wire(switch,1,g.shad(g.nodes['Mix Shader'].outputs[0],foam.outputs[0],w,'Seething crest'))
bank();stone();spindrift()
