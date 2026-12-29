"""Brushed strip with rolled arrises, sockets, countersinks and a wet tide mark.
The profile is inferred from the broad planar highlight on the reference bend.
"""
use('V  /  Shoes at the waterline')
def polished():
    m=basic('146 • cold rolled 316, satin polish','969692',.201,.991)
    g=Net(m,-2100,630,5)
    xyz=g.tc()
    length=g.attr('Sweep')
    u=g.noise(g.vx(xyz,(8,1056,8)),1.,3.14,.51,.116)
    v=g.noise(xyz,31.,4.24,.642,.33)
    patina=g.noise(xyz,261.,3.28,.579,.161)
    x,y,z=g.split(xyz)
    damp=g.map(g.mad(patina,.008,z),-.013,.046,1,0)
    polished=g.map(length,.12,.339,.143,.099)
    spec=g.add(polished,g.add(g.mul(v,.153),g.mul(g.sub(u,.5),.121)))
    spec=g.add(spec,g.mul(damp,-.0383))
    p=bsdf(m)
    wire(p,'Roughness',spec)
    brushed=g.ramp(g.add(g.mul(v,.224),g.mul(u,.776)),[(.177,'7b7871'),(.443,'767775'),(.674,'94948f'),(.814,'c3c2bd')],name='Brushed grain')
    wire(p,0,g.mix(brushed,'575952',g.mul(damp,.73)))
    wire(p,'Normal',g.bump(patina,.000011,.336,g.bump(u,.000012,.245)))
    return m
def rail():
    # One foot flush with the stone at .00015. The other is on step three at -.624.
    name=O('146 / Pool rail').name
    drop(O(name))
    base=basic('Chrome • 316 fixing','858582',.237,.944)
    grout=basic('Chrome • isolator and gasket','423d37',.452)
    mate=polished()
    start(H)
    y0=11.415
    pts=spline([(x,y0,z)for x,z in [
        (-.669,.0023),(-.669,.218),(-.669,.378),(-.666,.458),(-.658,.506),(-.644,.544),(-.622,.577),
        (-.589,.603),(-.556,.617),(-.504,.6187),(-.441,.606),(-.369,.583),(-.27,.531),(-.143,.444),(-.027,.326),
        (.065,.195),(.124,.053),(.163,-.085),(.189,-.22),(.223,-.465),(.233,-.611)]],11)
    # Flat-bar profile with a tiny radius. Front edges catch light at different angles.
    profile=perimeter(.0352,.0176,.0023,0,n=5)
    cross=[]
    for i,v in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        r=V((0,1,0));b=t.cross(r)
        row=[v+r*a+b*f for a,f,_ in profile]
        cross.append(row)
    grid(cross,mate,True,True)
    add(cross[0],[tuple(range(len(profile)-1,-1,-1))],mate)
    add(cross[-1],[tuple(range(len(profile)))],mate)
    # Face flanges track immersion. Slightly recessed two screws, gasket and weld foot.
    for j,v in enumerate(pts[::len(pts)-1]):
        A=T(v.x,v.y,(-.624 if j else .00015))
        w=.067 if j else .041
        fillet(A,(0,0,.00058),(w,.082,.00115),.0005,grout)
        fillet(A,(0,0,.00257),(w-.001,.079,.00319),.00136,base)
        fillet(A,(0,0,.00395),(.0243,.045,.00456),.002,base)
        if j:fillet(A,(0,0,.0098),(.026,.046,.015),.0026,base)
        for v0 in (-.03,.03):
            lathe((0,v0,.00352),[(.0,0),(.00389,0),(.00364,.00109),(.00286,.00153),(.00124,.00156),(.00123,.00081)],base,20,A)
            cyl((0,v0,.00436),.00124,.00018,grout,6,A)
    o=finish(name)
    nv=np.zeros(len(o.data.vertices),dtype='f')
    nv[:len(pts)*len(profile)]=np.repeat(np.linspace(0,1,len(pts)),len(profile))
    attr(o.data,'Sweep',nv)
    for other in list(D.objects):
        if " / Pool rail" in other.name and other!=o:replace_mesh(other,o.data)
rail()
def softbox():
    for name,power in [('Cloud • top diffusion',.314),('Cloud • spill into pool',.276)]:
        light=O(name)
        key=light.data.animation_data.action.fcurves.find('energy')
        for k in key.keyframe_points:k.co.y*=power
        key.update()
        light.visible_glossy=False
softbox()
use('V  /  Standing and sitting')
preview('208 A hand on the rail',H,(-1.571,10.176,.909),(-.332,11.446,.217),54,74,fstop=6.3)
preview('209 Five seconds at the lip',H,(-.951,10.379,.829),(.138,11.457,-.036),70,74,fstop=8)
preview('210 A step from the pool',H,(-1.321,9.173,1.552),(-.135,12.1,.623),29,74,focus=False)
preview('211 Under the rolled edge',H,(-2.36,10.541,.366),(-.934,10.999,.029),55,74,fstop=6.7)
preview('212 Bright morning looking east',H,(-1.266,10.25,1.27),(.166,17.2,.182),28,110,focus=False)
