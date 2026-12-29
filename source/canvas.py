"""Lunch in the shade at the shore. Four-sided, tensioned cotton canopies,
vent caps, hardwood struts, hems and pull ropes. Nothing is camera-facing."""
def fabric(name,base,dark,thin=False,strength=.194):
    m=basic(name,base,.571,Sheen_Weight=.186,Sheen_Roughness=.511)
    p=bsdf(m);g=Net(m,-1694,870,5)
    co=g.tc()
    cloud=g.noise(co,6.,5.566,.558,.252)
    fibres=g.noise(co,513.,2.44,.643,.311)
    tint=g.mix(dark,base,g.map(g.add(g.mul(cloud,.623),g.mul(fibres,.377)),.2,.73))
    wire(p,0,tint);wire(p,'Normal',g.bump(fibres,.00041,.508,g.bump(cloud,.0013,.687)))
    if thin:
        tr=g.new('BsdfTranslucent')
        wire(tr,'Color',tint)
        wire(first(g.nodes,'OUTPUT_MATERIAL'),0,g.shad(p.outputs[0],tr.outputs[0],strength))
    return m
def terrace():
    use('V  /  Under the two palms')
    zinc=M('Satin aluminium');silver=M('Chrome • bath');patina=M('Brushed stainless')
    m=basic('Hawker • long grain parasol spar','5a402a',.481)
    g=Net(m,-1632,531,6)
    co=g.tc()
    st=g.noise(g.vx(co,(122.,97.,2.)),1.,4.31,.611,.24)
    q=bsdf(m);wire(q,0,g.ramp(st,[(.24,'321f14'),(.56,'664329'),(.727,'866344')]))
    wire(q,'Normal',g.bump(st,.00052,.429))
    dark=M('Black ash • sawn edge')
    fibre=fabric('Parasol • oyster drill','fffdfa','d8d1c1',True,.138)
    hem=fabric('Parasol • rolled hem','efe8d5','dad0ba',True,.088)
    cord=basic('Parasol • twisted cotton','d6c9b3',.659)
    darkweave=fabric('Cabana • woven sling','493a31','241d19')
    pearl=fabric('Cabana • canvas piping','a2eeed','58c4ce')
    teals=[fabric('Cabana • turquoise '+str(i),a,b) for i,(a,b) in enumerate([('53e1e6','159da2'),('20cdd2','23928c'),('4cd1dd','128d96')])]
    rng=random.Random(67123);U=rng.uniform
    def parasol(x,y,r0,phi,zfinal,hero=False,lean=0):
        z0=height(x,y)-.057
        B=T(x,y,z0,phi)@R(lean,'Y')
        z=zfinal-z0
        rod((0,0,0),(0,0,z+.021),.0317,m,21,B,.0267)
        lathe((0,0,0),[(.19,-.019),(.186,.093),(.127,.119),(.061,.139),(.054,.321),(.032,.324)],M('White-cast cement • trowelled'),36,B)
        for height0 in [z-.866,z-.106,z+.023]:
            lathe((0,0,height0),[(.026,-.048),(.044,-.044),(.044,.022),(.041,.031),(.03,.032)],dark,23,B)
            cyl((0,0,height0-.011),.04431,.012,patina,24,B)
        # Stiff corners, slightly slack centres. Panel depth has a seam at every rib.
        for k in range(4):
            P=B@T(a=k*pi*.5)
            for sig in (-1,1):
                def point(t,q):
                    X=r0*t;Y=sig*q*X
                    p=.0135*sin(t*13.4+q*2+k)*sin(pi*q)*t*t
                    sag=.037*sin(q*pi)*sin(t*pi*.938)
                    warp=.0031*sin(74*q+sin(3*t))*exp(-q*3.57)*sin(pi*t)
                    return P@V((X,Y,z-.389*t-.124*t*q**1.75-.023*sin(q*pi)*t+.031*sin(t*pi)-sag+p+warp))
                # 8 panels, each constrained at the centre strut and at a corner.
                ts=np.linspace(.122,1.,21)
                rows=[[point(t,q) for q in np.linspace(0.,1.,24)] for t in ts]
                grid(rows,fibre,True,False,sig<0)
                pipe(rows[-1],.0052,hem,n=7)
                pipe([point(t,1)for t in ts],.0033,hem,n=6)
                grid([[point(t,q)+V((0.,0.,.057+.028*t)) for q in np.linspace(0.,1.,12)] for t in np.linspace(.008,.243,7)],fibre,True,False,sig<0)
                pipe([point(.243,q)+V((0,0,.0638)) for q in np.linspace(0.,1.,18)],.0049,hem,n=6)
                if sig==1:
                    for q in (0.,1.):
                        heightoff=.017
                        u=P@V((.023,q*.023,z-.046));v=point(.997,q)-V((0,0,heightoff+.0095))
                        beam(u,v,.029,.035,m)
                        center=u.lerp(v,.556)
                        rod(P@V((0.,0.,z-.869)),center,.0131,m,11)
                        rod(center-V((.02,0,0)),center+V((.02,0,0)),.0066,silver,11)
                        cyl((0,0,0),.0195,.037,hem,8,T(*v))
        lathe((0,0,z+.051),[(.058,0),(.065,.013),(.038,.034),(.028,.041),(.001,.046)],hem,22,B)
        for i in range(3):
            x0=.043+i*.01
            C=B@T(x0,0,0,U(-.05,.05))
            pts=spline([(0,-.01,z-.114),(.012,-.02,z-.514),(.053,-.022,z-.752-.037*i),(.032,-.018,z-.792-.037*i),(.009,-.005,z-.718-.02*i),(-.005,.008,z-.429)],6)
            pipe(pts,.0043,cord,C,n=7)
        for j in range(4):ring((0,0,z-.756+j*.008),.079,.079,.037,0,.0048,cord,B)
    def sling(x,y,theta,beta):
        B=T(x,y,height(x,y)-.069,theta)
        for side in (-1,1):
            xx=side*.324
            for a0,b0 in [((xx,-.404,.0),(xx,-.471,.416)),((xx,.821,.0),(xx,.72,.414)),
                       ((xx,-1.071,.354),(xx,1.158,.354)),((xx,-.862,.0),(xx,-.846,.353))]:
                beam(a0,b0,.047,.049,m,B)
            beam((xx,-.459,.394),(xx,-.46-.838*cos(beta),.394+.838*sin(beta)),.038,.053,m,B)
            # Independent ratchet and hinged prop for each actual backrest
            # angle. Both ends are through-bolted. The rack is screwed into
            # a continuous side bearer, including the unused detents.
            box((xx,-.932,.381),(.043,.222,.008),patina,B)
            foot=V((xx+side*.023,-1.015,.4))
            head=V((xx+side*.023,-.46-.557*cos(beta),.394+.557*sin(beta)))
            for i in range(3):
                y0=-1.015+.082*i
                box((xx,y0,.396),(.039,.026,.023),patina,B)
                if i>0:cyl((0,0,0),.0058,.048,zinc,12,B@T(xx,y0,.395)@R(pi/2,'Y'))
            rod(foot,head,.0126,patina,16,B)
            for center in [foot,head,V((xx,-.459,.384))]:
                cyl((0,0,0),.0154,.074,zinc,16,B@T(xx,center.y,center.z)@R(pi/2,'Y'))
                cyl((0,0,0),.0072,.004,dark,6,B@T(xx+.037*side,center.y,center.z)@R(pi/2,'Y'))
        for zz in (.205,.321):
            for yy in (-.447,.791):box((0,yy,zz),(.674,.042,.049),dark,B)
        for C,d in [(B@T(0,.338,.409),1.562),(B@T(0,-.464,.405)@R(-beta)@T(0,-.421,0),.842)]:
            fillet(C,(0,0,0),(.616,d,.071),.021,darkweave,4)
            ring((0,0,.021),.618,d+.002,.022,0,.00274,dark,C)
            for j in range(6):
                box((0,-d*.42+j*d*.168,-.047),(.616,d*.16,.022),dark,C)
    def cushion(x,y,phi,shade):
        B=T(x,y,height(x,y)-.072,phi)
        rows=[];seam=[];noise=U(-pi,pi);s0=U(.88,1.)
        for i,t in enumerate(np.linspace(-1.569,1.569,43)):
            row=[];r=abs(cos(t))**.588
            for j in range(72):
                a=j*tau/72
                folds=.024*sin(a*5+t*2+noise)+.031*sin(a*3-1.6*t)+.012*cos(a*17+t*3.7)*sin(t+noise*2)
                fold=.043*exp(-.8*abs(t))*cos(4*a+.8*t+noise)
                pinch=sin(11*a+1.587*t+noise)+.465*cos(14*a-3.41*t)
                pleats=.042*sin(3*a+noise)*cos(2.03*t)*exp(-(.45+.55*pinch)**2*4.7)
                v=r*(1.+folds+fold+pleats+.0139*sin(8*a-2.131*t))
                px=.521*v*cos(a);py=.581*v*sin(a)
                pz=.237+.229*copysign(abs(sin(t))**.63,t)
                pz-=.277*exp(-6.*(px**2+(py-.099)**2))*ramp(t,.0,.913)
                pz+=.219*max(0,-py)*ramp(t,-.354,.67)
                pz+=.056*cos(a*3+t*4)*r*ramp(t,-.6,.36)+.014*sin(a*7.+t*1.22)*r+.011*(pinch+.391)*r
                row.append(B@V((px,py,pz*s0)))
            rows.append(row)
        grid(rows,teals[shade%3],True,True)
        for i in [13,33]:pipe(rows[i],.0037,pearl,loop=True,n=6)
        for j in (12,35,47,66):pipe([r[j]for r in rows],.0026,pearl,n=6)
    # Table and seats below the closer parasol. Keep the served lunch separate.
    old=O('Hawker / Teak table 17')
    me=old.data;pts=verts_of(me)
    assert len(pts)==800
    def affine(i,j,B):
        xyz=pts[i:j]
        xyz[:]=xyz@np.array(B,'f')[:3,:3].T+np.array(B,'f')[:3,3]
    q=T(11.133,18.288,-.177,-.057)
    fx=q@T(11.439,16.888,-.183,.112).inverted()
    affine(0,96,fx)
    dishes=O('Hawker / Tableware 17').data
    dishes.transform(fx);dishes.update()
    chair_pos=[]
    for index,X,Y,t in [(96,11.232,17.392,-.062),(448,10.32,18.065,-1.296)]:
        # Derive a rigid frame from the lower corners of the diagonal legs.
        q0=pts[index:index+8]
        yaw=atan2(*(q0[1]-q0[0])[1::-1])-pi/2
        ori=T(a=yaw)
        # beam local X is its row direction. Reconstruct using the known
        # local centres of mass instead, with sign from the position.
        rear=pts[index:index+4].mean(0)
        front=pts[index+8:index+12].mean(0)
        yaw=atan2(-(front-rear)[0],(front-rear)[1])
        basepoint=V((float(rear[0]),float(rear[1]),0.))-T(a=yaw)@V((-.227,-.303,0))
        pose=T(basepoint.x,basepoint.y,-.183,yaw)
        B=T(X,Y,height(X,Y),t)
        affine(index,index+352,B@pose.inverted())
        chair_pos.append(list(B.translation))
    me.vertices.foreach_set('co',pts.ravel());me.update()
    print('INFO moved chairs',chair_pos,flush=True)
    for key in ('Hawker / Row of sun loungers','Hawker / White parasol'):
        drop(O(key))
    start(K)
    parasol(11.241,18.968,1.463,-.105,3.033,True,.021)
    finish('Hawker / White parasol • two chairs by the palm')
    start(K)
    for j,(x,y,phi) in enumerate([(.85,22.788,-.149),(5.561,23.44,.237),(9.451,23.549,-.127),(13.075,23.356,.114),(17.336,23.683,.271)]):
        parasol(x,y,1.139,phi,2.371+U(-.151,.077),lean=U(-.028,.012))
        for s0 in (-1,1):sling(x+s0*U(.667,.712),y+.477+U(-.294,.246),phi*.55+U(-.227,.183),U(.759,1.021) - (.426 if (j,s0)in ((1,-1),(4,1)) else .0))
        C=T(x,y+.579,height(x,y+.734)-.061,phi)
        for x0 in (-.172,.172):
            for y0 in (-.18,.18):box((x0,y0,.179),(.035,.035,.366),m,C)
        for i in range(5):box((0,(i-2)*.092,.363),(.438,.089,.031),m,C)
    for j,(xx,yy) in enumerate([(3.31,23.368),(7.621,23.43),(11.286,23.448),(15.446,23.625),(19.125,22.858)]):
        cushion(xx,yy,U(-.91,.72),j)
    finish('Hawker / Row of sun loungers and seafoam pillows')
    # Ground lights by the two trunks. Recessed, with an ivory collar.
    start(K);edge=basic('Aged fittings • aluminium','918f83',.314,.369)
    for x,y in [(13.973,16.839),(7.835,20.171)]:
        C=T(x,y,height(x,y)-.036)
        cyl((0,0,.11),.031,.274,edge,24,C)
        r=C@T(0,0,.209)@R(-.834)
        lathe((0,0,0),[(.0,-.142),(.037,-.129),(.044,-.067),(.043,.032),(.058,.032),(.058,.059),(.048,.061)],edge,24,r)
        cyl((0,0,.056),.046,.006,M('Vitreous porcelain'),23,r)
    finish('Hawker • two palm uplights')
terrace()
use('V  /  Standing and sitting')
preview('213 Two chairs in shade',K,(13.42,13.697,1.213),(11.343,18.454,.759),50,76,fstop=7.1)
preview('214 Out beyond lunch',K,(11.657,17.235,.971),(10.986,19.613,.933),37,76,focus=2.6,fstop=9.5)
