"""The red and white floatplane at the arrival dock, as seen from the beach.
Twin Otter proportions only; not a reproduction of an engineering drawing.
"""
group("Arrival  /  Floatplane")
tma_red=mat("Tail • lacquer red","a01417",.293,.12,"cd2426",(14,14,17),.00019)
tma_white=mat("Painted aluminium","d9d9d6",.303,.15,"fbfaf7",(13,18,21),.00014)
tma_black=mat("Tyre • black","16171a",.451,.229)
tma_glass=mat("Windscreen • smoke","0b151b",.141,.391)
tma_edge=mat("Gasket","15181a",.544)
tma_yellow=mat("Tip • signal yellow","f5c431",.39)
ropehemp=mat("Mooring line",'876949',.721,0,'afa48c',(30,11,35),.00048)
def floatplane(B):
    start(B)
    # station, beam, keel, crown
    sections=np.array([(-7.62,.081,2.616,2.929),(-7.21,.16,2.49,3.04),(-6.4,.262,2.361,3.026),(-5.483,.409,2.117,3.),(-4.31,.546,1.909,2.941),(-3.468,.71,1.618,2.934),(-2.63,.863,1.304,3.019),(-1.981,.91,1.229,3.12),(-.96,.947,1.216,3.231),(.0,.956,1.207,3.289),(1.92,.966,1.207,3.297),(3.71,.958,1.208,3.274),(4.27,.925,1.249,3.233),(4.74,.816,1.267,2.996),(5.353,.75,1.309,2.491),(5.832,.689,1.392,2.43),(6.737,.561,1.526,2.37),(7.553,.304,1.724,2.18),(7.824,.018,1.891,1.971)])
    def profile(y):
        return [float(np.interp(y,sections[:,0],sections[:,i])) for i in [1,2,3]]
    def flank(y,h,side,extra=.0):
        w,b,t=profile(y)
        d=np.clip((h-b)/(t-b),.001,.999)
        return (side*(extra+w*(1-abs(d*2-1)**2.66)**(1/2.66)),y,h)
    # The three panes on each side replace skin faces. Two narrow strips
    # around each opening form a raised gasket, sharing vertices with both.
    windows=[(3.977,4.688,.12,.90),(4.74,5.353,.12,.90),(4.53,5.353,.94,1.545)]
    def knots(lo,hi,n=2):
        return [lo,lo+.016,*np.linspace(lo+.032,hi-.032,n),hi-.016,hi]
    ys=sorted({y for y in np.linspace(-7.611,7.824,93) if not 3.71<y<5.832}
              | {3.71,3.85,4.11,4.19,4.27,4.36,4.45,4.61,5.45,5.61,5.75,5.832}
              | set(np.linspace(4.83,5.26,7)) | {y for l,r,_,_ in windows for y in knots(l,r)})
    def ring_angles(sill,head):
        upper=[*np.linspace(0,sill,6,endpoint=False),*knots(sill,head,11),*knots(head+.04,1.545,9)]
        return [*upper,pi/2,*(pi-q for q in reversed(upper)),*np.arange(22,42)*tau/42]
    # q is the section angle before the sill rises over the nose.
    angles=ring_angles(.12,.90)
    def margin(y,q):
        q=min(q,pi-q)
        return max(min(y-l,r-y,q-b,t-q) for l,r,b,t in windows)
    def sp(x):
        return copysign(abs(x)**.752,x)
    rows=[]
    for y in ys:
        w,b,t=profile(y)
        sill=np.interp(y,[3.71,3.977,4.27,4.74,5.0,5.2,5.353,6.737],[.12,.12,.14,.25,.43,.64,.86,.12])
        head=np.interp(y,[3.71,4.74,5.353,6.737],[.90,.94,1.08,.90])
        row=[]
        for q,a in zip(angles,ring_angles(sill,head)):
            lift=.006 if .008<margin(y,q)<.024 else 0
            row.append(((w+lift)*sp(cos(a)),y,(b+t)/2+((t-b)*.5+lift)*sp(sin(a))))
        rows.append(row)
    grid(rows,tma_white,True,True,True)
    mats.extend([tma_edge,tma_glass])
    for j,(y0,y1) in enumerate(zip(ys,ys[1:])):
        for i,(a0,a1) in enumerate(zip(angles,angles[1:])):
            d=margin((y0+y1)/2,(a0+a1)/2)
            if d>0:ids[j*len(angles)+i]=1 if d<.032 else 2
    # Swallow-tail sweep on both sides of the cabin.
    for side in (-1,1):
        def paint(y,s):
            w,b,t=profile(y)
            h=b+(t-b)*((.226+.184*s)+.391*exp(-((y+6.17)/2.64)**2)+.075*exp(-((y-.752)/2.261)**2))
            return flank(y,h,side,.0104)
        grid([[paint(t,v) for v in np.linspace(0,1,5)] for t in np.linspace(-7.405,5.281,95)],tma_red)
        pipe([paint(t,1.) for t in np.linspace(-7.369,5.211,83)],.012,woodseat,n=6)
        # Rounded windows and vestibule
        for j in range(8):
            y=-2.436+.824*j
            z=2.447+.022*cos(y)
            def panel(w,h,r,x):
                return [flank(y+v,z+u,side,x) for u,v,_ in perimeter(h,w,r,0,6)]
            p=panel(.388,.409,.108,.024)
            rim0=panel(.339,.363,.083,.031)
            grid([p,rim0],tma_black,True,True)
            grid([rim0,[flank(y,z,side,.031)]*len(rim0)],tma_glass,True,True)
            pipe(p,.006,steel,n=6,loop=True)
        for yc in [-1.571,3.338]:
            contour=[flank(yc+.99*v,2.289+u,side,.034) for u,v,_ in perimeter(1.639,.901,.105,0,7)]
            pipe(contour,.0092,tma_edge,n=7,loop=True)
            rod(flank(yc-.288,2.099,side,.051),flank(yc-.174,2.099,side,.046),.015,steel,10)
        for y in (5.142,6.67):
            rod(flank(y,1.98,side,.024),flank(y+.156,1.97,side,.023),.0125,carbon,8)
    # Vertical stabiliser, rudder gap and tail fairing
    poly=[(-7.835,2.829),(-7.766,5.988),(-7.594,6.13),(-6.721,6.08),(-4.544,3.14),(-3.284,2.907),(-5.019,2.74)]
    for x in (-.123,.123):
        p=[(x,y,z) for y,z in poly]
        add(p,[tuple(range(len(p)))],tma_red)
        rod((x,-7.159,3.727),(x,-7.1,6.089),.011,carbon)
    grid([[(x,y,z) for y,z in poly] for x in (-.124,.124)],tma_red,False,True)
    finish("Otter / Cabin, windshield & rudder",.0039)
    # high wing built from tapered, cambered airfoil sections
    def foil(C,stations,m):
        rows=[]
        for x,y,z,chord,thick in stations:
            row=[]
            for t in np.linspace(0,tau,55,endpoint=False):
                q=(1-cos(t))*.5
                s=1 if t<pi else -1
                h=5*thick*(.2969*sqrt(q)-.126*q-.3516*q*q+.2843*q**3-.1036*q**4)
                row.append(C@V((x,y-chord*q,z+chord*(s*h+.078*q*(1-q)))))
            rows.append(row)
        grid(rows,m,True,True)
    start(B)
    for side in [-1,1]:
        C=Matrix.Diagonal((side,1.,1.,1.))
        foil(C,[(x,2.854-max(0,x-3.61)*.043,3.263+x*.016,2.035-max(0,x-4)*.061,.146) for x in (.0,1.,3.55,5.31,8.77,9.481)],tma_white)
        foil(C,[(9.481,2.602,3.415,1.701,.146),(9.816,2.525,3.439,1.561,.143),(9.905,2.418,3.517,1.394,.043)],tma_red)
        foil(C,[(.0,-5.443,3.456,1.937,.142),(2.643,-5.878,3.719,1.426,.141),(3.145,-5.947,3.766,1.31,.098)],tma_white)
        for d in [0.,.233]:
            beam((.852,1.521+d,1.281),(5.364,1.995+d,3.367),.076,.086,tma_white,C)
        for x in [3.43,4.744,6.35,7.576]:beam((x,.964,3.281),(x,.566,3.236),.059,.064,steel,C)
        # Tapered turboprop nacelle profile over each float
        x=2.388
        def profile_engine(y):
            return float(np.interp(y,[.742,1.281,1.748,2.683,3.252,3.706,3.93],[.093,.296,.428,.546,.471,.411,.313]))
        grid([[C@V((x+profile_engine(y)*cos(a),y,3.174+.887*profile_engine(y)*sin(a))) for a in np.arange(24)*tau/24] for y in np.linspace(.742,3.933,14)],tma_red,True,True)
        rod((x,3.805,3.174),(x,3.997,3.174),.321,tma_black,28,C)
        rod((x,3.997,3.174),(x,4.391,3.174),.224,tma_white,26,C,.018)
        rod((x+.414,2.654,3.012),(x+.589,2.277,2.881),.084,steel,12,C,.103)
        for i in range(3):
            D=C@T(x,4.028,3.174)@R(.852+i*tau/3,'Y')
            grid([[D@V((q,y*h,z)) for y,h in [(-1,.039),(1,.022)]] for q,z in [(.174,-.025),(.423,-.096),(.913,-.077),(1.327,-.052),(1.358,.018),(.921,.096),(.531,.117),(.174,.036)]],tma_black,False,True)
            box((1.315,0,-.015),(.046,.077,.087),tma_yellow,D)
        # twin floats, stepped keel and lateral spreaders
        x=2.068
        sections0=[(-4.19,.124,-.021,.338),(-3.82,.277,-.143,.366),(-1.75,.41,-.293,.411),(.027,.433,-.316,.52),(.125,.433,-.191,.534),(2.91,.47,-.331,.543),(4.91,.443,-.192,.538),(5.822,.313,.014,.615),(6.421,.039,.479,.686)]
        rows=[]
        for y,w,b,t in sections0:
            rows.append([C@V((x+v*w,y,b+h*(t-b))) for v,h in [(0,.0),(.89,.193),(1,.237),(.717,.888),(.552,1),(-.552,1),(-.717,.888),(-1,.237),(-.89,.193)]])
        grid(rows,tma_white,False,True)
        for f,rev in ((rows[0],True),(rows[-1],False)):
            add(f,[tuple(range(len(f)))[::-1 if rev else 1]],tma_white)
        for j in range(3):box((x,-.919+j*1.775,.522),(.512,.746,.026),tma_edge,C)
        for k in [-1,1]:
            for y in [-.936,2.341]:
                beam((.677,y+.292*k,1.464),(x,y+.787*k,.481),.117,.093,tma_white,C)
        rod((x,4.071,.587),(x,4.257,.587),.022,steel,14,C)
        for k in [-1,1]:
            rod((0,k*1.891+.53,.429),(x,k*1.891+.53,.429),.058,tma_white,12,C)
        for r,m in [(.608,tma_white),(.571,tma_black),(.542,tma_white)]:
            cyl((0,0,0),r,.016,m,64,C@T(.127+.063*(.609-r),-6.663,4.677)@R(pi/2,'Y'))
        for word,p,size,m in [('TMA',(.15,-6.663,4.666),.286,tma_red),('8Q-TAG',(.498,-4.916,2.459),.306,tma_black),('TRANS MALDIVIAN AIRWAYS',(.97,1.038,2.027),.181,tma_white)]:
            X=B@T(side*p[0],p[1],p[2],side*pi/2)@R(pi/2)
            serif(word,X,size,m,'Otter / Lettering')
    finish("Otter / Airfoils, floats, struts & airscrews")
    start(B)
    for y in [-5.872,-3.13,-1.71,4.014]:
        _,_,z=profile(y)
        rod((0,y,z),(0,y-.056,z+.159),.012,carbon,7)
    rod((0,-7.357,6.058),(.0,-7.377,6.294),.02,steel,8)
    cyl((.0,-7.364,6.184),.056,.099,scarlet,16)
    # The apron and the two water floats do not share an origin. The
    # standing ends turn around steel cleats placed on the last whole plank.
    for sign in (-1,1):
        cleat=B.inverted()@arrival@T(.311+sign*2.529,20.312,-1.5525,sign*.341)
        box((0,0,.012),(.241,.148,.024),steel,cleat)
        for sx in (-1,1):
            for sy in (-1,1):
                cyl((.097*sx,.054*sy,.026),.008,.009,zinc,10,cleat)
            cyl((.072*sx,0,.089),.024,.141,steel,20,cleat)
        rod((-.179,0,.164),(.179,0,.164),.0267,steel,22,cleat)
        for k in range(3):
            pipe([(.071*cos(v)+copysign(.018,cos(v)),.041*sin(v),.075+.023*k+.005*cos(v))for v in np.linspace(0,tau,57)],.0115,ropehemp,cleat,10,True)
        bow=V((sign*2.068,-3.588,.369))
        lathe(bow,[(0,-.018),(.048,-.014),(.048,.003),(.023,.009),(.018,.061),(.036,.065),(.036,.081),(0,.081)],steel,21)
        rope_end=cleat@V((.033*sign,.033,.122))
        q0=bow+V((0,-.014,.04))
        rope=[q0.lerp(rope_end,t)-V((0,0,.033*sin(pi*t)))for t in np.linspace(0,1,24)]
        pipe(rope,.0138,ropehemp,n=10)
        pipe([(bow.x+.026*cos(t),bow.y+.026*sin(t),.407+.019*t/tau)for t in np.linspace(0,tau,29)],.0119,ropehemp,n=9)
    finish("Otter / Moorings")
plane_anchor=arrival@T(.537,25.258,-2.173,-.051)
floatplane(plane_anchor)
still("63 Afloat",plane_anchor,(27.32,14.36,4.194),(-.18,-1.572,1.844),38.55)

