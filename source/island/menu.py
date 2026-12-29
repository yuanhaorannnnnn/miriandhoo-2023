"""Modelled pastries and tropical fruit. x,y are offsets on the service tray."""
def croissant(B,r=.023):
    # A tapered crescent; rolling the triangle produces overlapping darker laminations.
    def surface(t,a,xtra=0):
        q=1.191*t
        roll=3.71*t-.172*cos(a+.57*t)
        tooth=roll-math.floor(roll)
        score=sin(pi*tooth)**.683
        radius=(.122+.904*(max(0,1-t*t)**.566))*r
        radius*=.876+.158*score+.032*sin(16*t+.644)*cos(5*a+.627)+.028*cos(47*t-3*a)
        radius+=xtra
        p=(.071*sin(q)+.631*radius*cos(a)*sin(q),.048*(.496-cos(q))-.974*radius*cos(a)*cos(q),radius*.87*sin(a)+.0085*(1-t**2))
        return B@V(p)
    N0=114
    grid([[surface(t,a) for a in np.linspace(0,tau,40,endpoint=False)] for t in np.linspace(-1,1,N0)],flaky,True,True)
    for j in range(-3,4):
        for k in range(4):
            pts=[]
            for i,a in enumerate(np.linspace(-.058,pi+.142,35)):
                u=(j+.172*cos(a+.16*j)+.036*k+.008*cos(5*a+j))/3.71
                pts.append(surface(u,a,.00021+k*.00008))
            pipe(pts,.00082 if k==0 else .00046,glazed if k else pastrypale,n=5)
    for j in range(76):
        t=U(-.921,.929);a=U(.06,3.049)
        oval(I,surface(t,a,.00006),(U(.00074,.00233),U(.0004,.0013),.00044),pick([flaky,pastrypale,glazed]),5)
def pastry(B):
    for j in range(2):
        A=B@T(.003*j,-.036+j*.062,.016+.009*j,.078-.139*j)
        croissant(A,.0219)
    C=B@T(.007,-.035,.049,-.113)
    fillet(C,(0,0,0),(.089,.049,.038),.014,flaky,5)
    for j in range(6):
        q=[C@V((-.034+j*.014+.004*sin(17*t),.026*sin(t),.0194*cos(t))) for t in np.linspace(-1.48,1.48,15)]
        pipe(q,.0017,darkpastry,n=5)
    for j in range(3):
        D=B@T(-.037+.004*j,.015,.041+j*.014,.14*j-.117)@R(.083)
        fillet(D,(0,0,0),(.091,.087,.013),.005,crust)
        fillet(D,(0,0,.0066),(.084,.081,.001),.00043,toast)
        for k in range(36):
            xx,yy=U(-.039,.039),U(-.037,.037)
            dd=U(.0003,.00171)
            oval(D,(xx,yy,.007),(dd,dd*.511,dd*.183),pastrypale,5)
part('cutfruit')
def sunrise_egg(A,fried):
    t0=U(0,8)
    def vertex(t,a):
        r=.052*(1+.108*cos(a*3+t0)+.078*sin(7*a+t0)+.043*sin(a*13-t0)+.029*cos(31*a))+ .0007*sin(4*t+9*a)
        z=.0026+.0047*(1-t**1.69)+t*(.00131*cos(8*a-19*t)+.0009*cos(23*a+t))+.0012*cos(8*t+7*a)*sin(19*t-4*a)
        return A@V((r*t*cos(a),r*t*sin(a)*.874,z))
    angles=np.linspace(0,tau,74,endpoint=False)
    grid([[vertex(t,a) for a in angles] for t in np.linspace(.0008,1,23)],paleegg,True,True)
    grid([[vertex(t,a)+V((0,0,-d)) for a in angles] for t,d in [(1.,0.),(1.028,.0014),(1.021,.00242)]],browning,True,True)
    if not fried:
        oval(A,(.004,.003,.0063),(.0235,.021,.0133),yolk,32)
    for k in range(47 if fried else 18):
        a=U(0,tau);t=U(.29,.94) if fried else U(.739,1)
        p=vertex(t,a)
        s=U(.00063,.00311)
        oval(I,p,(1.6*s,s,s*.642),pick([browning,paleegg,paleegg] if fried else [paleegg,browning]),5)
def potato(A):
    # Ragged, lacy surface of a fried potato patty.
    p=spline([(-.041,-.014),(-.022,-.021),(.037,-.015),(.044,-.004),(.026,.009),(-.031,.026),(-.043,.009)],5,True)
    def point(u,z,scale):
        return A@V((u.x*scale,u.y*scale,z+U(-.0015,.00183)))
    grid([[point(u,z,sc) for u in p] for z,sc in [(.0,.814),(.003,1),(.013,.998),(.018,.837),(.019,.594),(.021,.003)]],hashb,True,True)
    for k in range(114):
        u=p[rng.randrange(len(p))]*U(.123,1.008)
        d=U(.0013,.004)
        oval(A,(u.x,u.y,.0184+U(-.00043,.00221)),(d*.635,d,d*.473),pick([hashb,browning,hashb,glazed]),5)
def sausage(B):
    def at(t,a):
        r=.00987*(1+.035*sin(9*a+t)+.042*sin(t*15+3*a))*(1-max(.0,(abs(t)-.8)/.2)**2)**.521
        return B@V((t*.047,r*cos(a)+.0048*t*t,r*sin(a)))
    grid([[at(t,a) for a in np.linspace(0,tau,22,endpoint=False)] for t in np.linspace(-.9999,.9999,32)],veal,True,True)
    for j in range(4):
        t=-.678+.407*j
        pipe([at(t+.091*cos(a),a) for a in np.linspace(.368,1.847,12)],.00047,browning,n=5)
def rasher(B):
    def at(t,w):return B@V((t*.089-.043,w*.013*(1+.12*cos(t*18))+.007*sin(t*8.6),.007+.005*sin(t*14+w*.6)+.003*cos(24*t+w*3)+t*.004))
    for lo,hi,m in [(-1,-.67,fatty),(-.67,.39,streaky),(.39,.496,fatty),(.496,1,streaky)]:
        grid([[at(t,w) for w in np.linspace(lo,hi,4)] for t in np.linspace(0,1,31)],m)
    for w in (-1,1):pipe([at(t,w) for t in np.linspace(0,1,38)],.00139,darkpastry,n=5)
def hotdish(B,k):
    sunrise_egg(B@T(-.021*k,-.018,.0006),k==1)
    sausage(B@T(-.012*k,.044,.011,.18*k))
    potato(B@T(.046*k,.016,.002,.666*k))
    potato(B@T(.047*k,.031,.023,1.12*k)@R(.177))
    for i in range(2):
        rasher(B@T(-.037*k,-.042+i*.014,.014+i*.004,-.336*k))
def platefood():
    start()
    pastry(T(-.214,.156,.087))
    fruitplate(T(.206,.154,.087))
    finish("Floating basket / Pastry, toast and tropical fruit")
    start()
    for k in (-1,1):hotdish(T(k*.123,-.076,.087,-.166*k),k)
    finish("Floating basket / Hot plates")
def napkinrolls():
    start()
    for k in [-1,1]:
        B=T(k*.045,-.222,.114,.22*k)@R(-.025)
        def at(v,t,d=.0):
            r=.027+.0041*sin(5*t+v*9)+.0037*cos(7*t+v*24)-.00163*sin(34*v)+d
            r*=1-.229*exp(-(v/.023)**2)
            return B@V((r*cos(t),v+.00347*sin(t*4+17*v),r*sin(t)))
        grid([[at(v,t) for t in np.linspace(0,tau,44,endpoint=False)] for v in np.linspace(-.077,.11,41)],teatowel,True,True)
        for sign in [-1,1]:
            y=-.076 if sign==-1 else .109
            pipe([at(y,t) for t in np.linspace(0,tau,46)],.0013,linen,n=5,loop=True)
            for j in range(2):
                grid([[at(y+sign*(-.011-j*.0061+u),t,.0009) for t in np.linspace(0,tau,41,endpoint=False)] for u in (-.002,.002)],hem,True,True)
            pipe([B@V((.00064*t*cos(t),y,.00064*t*sin(t))) for t in np.linspace(0,40.,143)],.00218,satin,n=5)
        D=B@R(pi/2)
        lathe((0,0,.0),[(.023,-.017),(.031,-.017),(.031,.018),(.023,.018)],hem,40,D)
        fork(B@T(k*.043,.037,-.021,-.11*k))
        # the knife lies on the other side of the rolled linen
        fillet(B,(-.029*k,-.011,-.021),(.011,.111,.005),.0025,silver)
        fillet(B,(-.032*k,.071,-.016),(.015,.078,.0038),.00188,brushed)
    finish("Floating basket / Damask and silver")

