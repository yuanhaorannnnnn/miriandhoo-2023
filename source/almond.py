"""Over the occupied table. Use the existing beach-almond as the parent.
The light leaks through actual gaps between moving leaves."""
use('V  /  The late lunch')
def branches():
    bark=M('Laurel • bark')
    twig=basic('Terminalia • shoots','645636',.659)
    rib=basic('Terminalia • midribs','929344',.53)
    cluster=[]
    for j,(a,b) in enumerate([('16331a','5e8730'),('254420','90a237'),('223d11','677c26'),('365022','9aa748'),('382813','ac6229')]):
        m=basic('Beach almond • blade '+str(j),a,.466)
        g=Net(m,-1820,521,6);p=bsdf(m)
        uv=g.attr('Blade surface','Vector');t,v,c=g.split(uv)
        soft=g.noise(g.tc(),14,5.,.679,.472)
        vein=g.math('ABSOLUTE',g.math('SINE',g.mad(g.sub(t,g.mul(g.math('ABSOLUTE',v),.123)),26.,0)))
        structure=g.mix(a,b,g.mul(g.add(c,soft),.47))
        veinmask=g.map(vein,.192,.021)
        glow=g.mix(structure,'94a14c',g.mul(veinmask,.298))
        wire(p,0,glow);wire(p,'Normal',g.bump(veinmask,.000122,.34))
        bs=g.new('BsdfTranslucent');wire(bs,0,g.mix(glow,(1.14,1.489,.748),1,'MULTIPLY'))
        wire(first(g.nodes,'OUTPUT_MATERIAL'),0,g.shad(p.outputs[0],bs.outputs[0],.262))
        cluster.append(m)
    rr=random.Random(20126);U=rr.uniform
    Z=V((0,0,1))
    start(K);refs=[]
    def branch(a,b,r1,r2):
        mid=a.lerp(b,.526)+V((U(-.06,.06),U(-.049,.07),U(-.096,.091)))
        ln=spline([a,mid,b],4)
        for j in range(len(ln)-1):rod(ln[j],ln[j+1],r1+(r2-r1)*j/8,bark if r1>.018 else twig,7,I,r1+(r2-r1)*(j+1)/8)
        return ln
    def leaf(startpoint,ang,age):
        a=V((cos(ang),sin(ang),0));b=V((-a.y,a.x,0))
        vert=U(-1.367,1.146);width=U(.027,.055)
        lean=U(-.84,.91);end=U(.113,.237)
        fade=U(.71,1.41)
        bright=U(.09,.926)
        mid=[];rows=[];uv0=[]
        for t in np.linspace(.0,1.,12):
            p=startpoint+a*end*(t*cos(vert)+t*t*.09)+Z*end*(t*sin(vert)-t**2*.587*fade)
            p+=b*end*.117*t*t
            mid.append(p)
            w=width*(.016+sin(pi*(t**1.373))**.736)
            row=[]
            for v in (-1,-.67,-.236,.0,.3,.74,1.):
                row.append(p+b*(v*w)+Z*w*(lean*v-.27*v*v+.062*abs(v)*sin(t*17+age)))
                uv0.append((t,v,bright))
            rows.append(row)
        refs.append((len(verts),uv0))
        grid(rows,cluster[4 if age>.959 else rr.randrange(4)],True,False,True)
        pipe(mid[:10],.00081,rib,n=4)
    # Align the branch fork to the real trunk in the model. Avoid the roof.
    root=V((-6.385,13.753,3.246))
    elbow=V((-5.657,12.176,3.528))
    tip=V((-4.591,11.057,3.677))
    A=branch(root,elbow,.087,.049)
    B=branch(elbow,tip,.052,.033)
    for j,(x,y,z) in enumerate([(-3.36,10.316,3.91),(-2.816,10.402,3.812),(-3.82,9.459,3.324),
            (-4.17,9.726,3.418),(-3.486,10.669,3.682),(-4.394,10.271,3.551),(-3.75,11.425,3.926),
            (-5.57,10.89,3.12),(-5.961,11.916,3.364),(-4.71,10.66,3.129)]):
        stem=branch(B[-(1+j%4)] if j<7 else B[2],V((x,y,z)),.032 if j<6 else .024,.009)
        for k in range(7):
            a=stem[2+k];b=a+V((U(-.483,.531),U(-.527,.373),U(-.164,.441)))
            branch(a,b,.0087,.005)
            for i in range(3):
                p=b+V((U(-.24,.293),U(-.28,.27),U(-.176,.219)))
                rod(b,p,.00366,twig,5,I,.0023)
                ang=U(-pi,pi)
                for k2 in range(rr.randrange(4,8)):leaf(p,ang+k2*2.4,U(0.,1.))
    tree=finish('Hawker / Indian almond over the table')
    uv=np.zeros((len(verts),3),'f')
    for i,u in refs:uv[i:i+len(u)]=u
    attr(tree.data,'Blade surface',uv,'FLOAT_VECTOR')
    v=verts_of(tree.data)
    x,y,z=v.T;u=ramp(np.hypot(x-root.x,y-root.y),.19,4.4)
    phase=x*2.7-y*3.1+z*.41
    flexplant(tree,[(153.67,np.stack((.026*u,-.067*u,.011*u*np.sin(phase*.411)),1),.663,'Off the beach'),
         (64.11,np.stack((.017*u*np.sin(phase),.023*u*np.sin(phase*.743),.024*u*np.cos(phase)),1),1.96,'Canopy'),
         (34.724,np.stack((.007*u*np.sin(4*phase),.0061*u*np.sin(phase*3),.011*u*np.cos(phase*4)),1),1.641,'Sea air')])
branches()
