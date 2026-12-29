"""Small breaking crests on the house reef and denser shallow patch coral."""
group("Indian Ocean  /  Fore-reef")
surf_rng=rng.getstate()
rng.seed(19462)
def white_water():
    m=mat('Wash / bubbles','d5f2ee',.373)
    bs.inputs['Emission Color'].default_value=color('d2d0c7')
    bs.inputs['Emission Strength'].default_value=.00172
    co=node('TexCoord',-1219,-59)
    flow=node('VectorMath',-1036,-48);flow.operation='ADD';link(co,flow,0,'Object')
    for t in [1,2400]:
        flow.inputs[1].default_value=(0.,.384*(t-1)/24,.112*(t-1)/24)
        flow.inputs[1].keyframe_insert('default_value',frame=t)
    att=node('Attribute',-1011,475);att.attribute_name='Seafloor'
    d=node('TexNoise',-843,16,Scale=2.1,Detail=6.15,Roughness=.746,Distortion=.416)
    link(flow,d,0)
    dotted=comp("MULTIPLY",(att,'Fac'),d,-566,348)
    mx=node('MixShader',471,274)
    mapcurve(dotted,mx,0,[(.123,0.),(.517,.953),(.312,.382)],-283,375)
    trans=node("BsdfTransparent",151,549)
    link(trans,mx,1);link(bs,mx,2)
    link(mx,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
    bp=node('Bump',-181,-62,Strength=.486,Distance=.166)
    link(d,bp,'Height');link(bp,bs,'Normal')
    return m
spume=white_water()
def breakers():
    rng2=np.random.default_rng(4471)
    for j in range(3):
        u=np.linspace(-123,241,2386,dtype='f')
        v=np.linspace(-1.,1.,32,dtype='f')
        x,t=np.meshgrid(u,v)
        arc=np.interp(x,[-136,-120,-109,-97,-82,-65,-43,0,52,91,127,173,226,247],[-39,-6,13,33,51,64,68,68,66,61,54,47,31,22])
        arc=arc+7.88*ss(-75.,-6.,x)*(1.-ss(79.,149.,x))-.86+.91*np.sin(x*.072+1.61*j)+.397*np.cos(x*.244+.5*j)-j*(1.159+.144*j)
        arc+=.251*values(x,0*x,3.65,472+j)+.108*values(x,0*x,1.174,316+j)
        bulge=values(x,t,13.75,827+j)+.334*values(x,t,4.111,266+j)
        churn=values(x,t,.659,122+j)*.68+values(x,t,.321,879+j)*.524
        turbulence=values(x,t,.15,23+j)
        streak=ss(-.338+.157*j,.513+.118*j,bulge+.344*churn+.334*turbulence)
        streak*=1.-.94*ss(.1,.86,np.sin(x*.109+1.79)*.6+.225*bulge+.665*values(x,t,12.64,589))
        streak=np.maximum(streak,ss(-.008,.578,-np.cos(x*.117)+.25+.351*churn)*.86*ss(1.,-25.,x))
        band=(1-ss(.0,1,abs(t)))**.6
        weight=streak*band
        width=(.748 if j==0 else .351)*(1.14+.728*bulge+.533*churn)
        y=arc+t*width+.26*churn+.059*turbulence
        h=weight*(.264-.067*j+.069*churn+.075*turbulence)
        h+=.0001+.068*band+.029*turbulence-.026*(1-streak)
        rgba=np.ones((*x.shape,4),dtype='f')
        rgba[:,:,:3]=((.053+(.953-.093*j)*streak)*band)[:,:,None]
        lower=ss(-.29,.25,bulge)
        o=numeric_surface('Reef / Roller '+str(j+1),H@T(0,0,-2.2),x,y,h,spume,rgba)
        o.visible_shadow=False
        # Morph only local foam geometry. The broad shelf and shore do not translate.
        o.shape_key_add(name='Quiet')
        for k in (0,1):
            key=o.shape_key_add(name='Breaking '+str(k+1))
            co=np.stack([x+.114*(1-2*k)*band,y-(.348 if k else -.299)*band,h*(.631+.364*np.sin(x*.417+k*3.091))-.047*turbulence],axis=2)
            key.data.foreach_set('co',co.astype('f').ravel())
            for t in range(-24,2440,20):
                key.value=(.482+.479*cos(t*2*pi/(93+j*7)+j*.961+k*2.834))
                key.keyframe_insert("value",frame=t)
def coral_heads():
    # A few colonies are visible under the glass floor and in the lee of the house.
    bone=mat("Porites • bleached tips",'a0906d',.887,0,'cfbd84',(23,23,26),.027)
    umbercoral=mat("Porites • rubble",'4d472b',.886,0,'77633e',(16,17,23),.019)
    palealgae=mat("Algae • lagoon",'21362c',.875,0,'486944',(17,23,11),.031)
    olive=mat("Reef • algae",'143b37',.797,0,'79916b',(31,34,63),.018)
    bluemound=mat('Reef • blue sponge','133638',.779,0,'325a5b',(32,28,12),.023)
    xx,yy,zz,deep,coverage=reef_grid
    def at(p):
        ix=np.searchsorted(xx,p.x)-1;iy=np.searchsorted(yy,p.y)-1
        if ix<0 or iy<0 or ix>=len(xx)-1 or iy>=len(yy)-1:return -4.0,0.
        u=(p.x-xx[ix])/(xx[ix+1]-xx[ix]);v=(p.y-yy[iy])/(yy[iy+1]-yy[iy])
        z=(1-u)*((1-v)*zz[iy,ix]+v*zz[iy+1,ix])+u*((1-v)*zz[iy,ix+1]+v*zz[iy+1,ix+1])
        return float(z),float(coverage[iy,ix])
    for n in range(7):
        start(N)
        for j in range(389):
            if n in (0,1,2,3):
                p=N.inverted()@H@V((U(-24,43),U(-18,49),0))
            elif n==4:
                p=N.inverted()@H@V((U(-11,0),U(.5,19.5),0))
            elif n==5:
                p=E[rng.randint(0,11)].to_3d()+V((U(-16,14),U(-14,17),0))
            else:
                p=W[rng.randint(5,len(W)-5)].to_3d()+V((U(-16,16),U(-21,19),0))
            z,cov=at(p)
            if z< -4.885 or (cov<.26 and j%3):continue
            size=U(.064,.59)*(.718 if n==4 else 1.)
            if n in (0,1,2,3,4):
                pl=H.inverted()@N@p
                if 12.32<pl.y<42.9 and -6.74<pl.x<26.:size*=.464
            m=pick([palealgae,olive,umbercoral,bluemound,palealgae,bluemound])
            for k in range(1 if j%2 else 3):
                B=T(p.x+U(-.6,.64)*size,p.y+U(-.732,.797)*size,z-.085,U(0,tau))
                h=U(.215,.664)*size;r=U(.524,1.467)*size
                spread=U(.68,1.29)
                rows=[]
                for sc,height in [(1.,-.42),(.877,.264),(.767,.741),(.539,1.047),(.001,1.18)]:
                    row=[]
                    for a in np.linspace(0,tau,9,endpoint=False):
                        q=r*sc*U(.713,1.411)
                        row.append(B@V((q*cos(a),q*sin(a)*spread,h*(height+U(-.14,.19)))))
                    rows.append(row)
                grid(rows,m,True,True)
                if n==4 and j%3==0:
                    for q in range(6):
                        x0=U(-.213,.217)*r;y0=U(-.177,.232)*r
                        root0=V((x0,y0,h))
                        top=root0+V((U(-.122,.115),U(-.086,.121),U(.109,.226)))
                        rod(root0,top,.009,olive,6,B,.006)
                        oval(B,top,(U(.029,.073),U(.026,.048),.0128),bone if q%3 else umbercoral,8)
        finish('Patch reef / Colony '+str(n+1))
breakers()
if 'oval' not in globals():
    def oval(B,p,dims,m,n=12):
        rx,ry,rz=dims
        lathe(p,[(rx*cos(t),rz*sin(t)) for t in np.linspace(-pi/2,pi/2,n//2+2)],m,n,B,ry/rx)
coral_heads()
rng.setstate(surf_rng)

