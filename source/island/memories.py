"""Deck fittings for the overwater villa.
Only dimensions and colour choices are stored, no photographs, faces or location tags.
"""
group("146  /  Terrace fittings")
pool_rail=mat('Handrail • brushed','858484',.296,.938)
dryplaster=mat('Waterline • ceramic','d7d5cd',.355,0,'f4f3eb',(11,33,5),.0008)
greycanvas=spun("Outdoor canvas • grey","716d65","b5b1ab",238,.75)
coolcanvas=spun("Outdoor canvas • grey seam","898780","dfdcd2",176,.77)
boot=mat("Deck shoe • rubber","1e2125",.595)
peach=mat("Hibiscus • foam sole","d9958a",.619,0,"ffbcae",(161,167,198),.0007)
seamrose=mat("Hibiscus • straps","763338",.457)
bluebag=spun("Marine blue • vest","003898","0855bd",199,.599)
webbing=spun("Graphite • flotation","171f29","272b37",221,.811)
labelpatch=mat("Vest • sewn patch","e9e8de",.543)
umbraw=measured("Sunshade • plinth","plywood",(.757,.877,.03),(.024,.076,1.116),"602b16","994f2b",.418,.00037,(.36,.348))
stainfinish=measured('Broad window • casement','plywood',(.756,.517,.067),(.025,.014,.493),'744023','a25b35',.432,.00061,(.538,.013))
pattern=spun("Cabana • driftwood stripe","655e53","8b7e73",272)
def shutshade(B,sc=1.):
    # Solid timber ballast, internal crank and the gathered folds of the tied parasol.
    C=B@Matrix.Scale(sc,4)
    for j in range(4):
        box((.163*(1 if j%2 else -1),.164*(1 if j//2 else -1),.017),(.067,.067,.038),boot,C)
    grid([[C@V((x*r,y*r,z)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]] for r,z in [(.221,.033),(.228,.042),(.173,.418),(.167,.432),(.029,.433)]],umbraw,True,True)
    for sign in [-1,1]:
        lathe((0,0,0),[(.049,.0),(.05,.004),(.046,.011),(.039,.011),(.038,.0)],steel,32,C@T(.202*sign,0,.2)@R(sign*pi/2-.132*sign,'Y'))
        box((.204*sign,0,.201),(.017,.093,.038),boot,C)
    cyl((0,0,1.749),.029,2.871,woodseat,24,C)
    for z in [.447,1.47,3.162]:cyl((0,0,z),.036,.045,steel,24,C)
    top=3.182
    for j in range(10):
        # Each gore runs along the full height with narrow and rounded pleats.
        def vertex(t,u):
            a=tau*(u+j)/10+.19*t+.052*sin(7*t+j)
            tab=exp(-((t-.672)/.072)**2)
            r=.077+min(1,t*6)*(.067+.09*sin(pi*u)**.737+.032*sin(5*pi*u+.32*j))
            r*=1-.334*tab+.089*t+.068*cos(12*t+2*j)+.062*sin(7*t+4*j)
            z=top-t*(2.148+.129*sin(1.891*j)+.052*cos(u*pi*2)*t*t+.127*sin(u*pi)**.59)
            z+=.042*sin(5*pi*t+4*u+j)*t
            return C@V((cos(a)*r+.014*sin(14*t),sin(a)*r,z))
        grid([[vertex(t,u) for u in np.linspace(.0,1,12)] for t in np.linspace(.0,1,41)],greycanvas)
        pipe([vertex(t,.007) for t in np.linspace(.0,1,33)],.0037,coolcanvas,n=6)
        pipe([vertex(1,u) for u in np.linspace(.0,1,24)],.0051,coolcanvas,n=6)
    lathe((0,0,0),[(.164,1.602),(.169,1.611),(.154,1.711),(.151,1.719)],coolcanvas,48,C)
    lathe((0,0,0),[(.241,2.755),(.204,2.967),(.151,3.116),(.111,3.192),(.068,3.226),(.001,3.23)],greycanvas,38,C)
    cyl((0,0,3.234),.059,.054,carbon,24,C)
    grid([[C@V((.151+t*.131+.036*sin(7*t+u),.031+.046*u+.033*cos(11*t),1.654-.374*t+.016*u)) for u in np.linspace(-1,1,7)] for t in np.linspace(0,1,25)],coolcanvas)
def zfold(B):
    """Folded pool towels; broad woven chevrons rather than printed photographs."""
    # gravity pulls the towel down at the seat and over the front edge
    xline=np.linspace(-.384,.384,54)
    def p(x,y):
        dy=max(y-.911,0)
        z=.496+.432*max(0,-y-.223)+.021*sin(x*24+y*3.3)*(.86+.13*sin(y*12))+.021*cos(13*y+7*x)
        z-=max(abs(x)-.333,0)*1.13
        z+=.014*sin(58*x-6*y+sin(y*3))
        return B@V((x+.044*sin(y*5),min(.911,y)+.061*(1-exp(-dy*13)),z-dy))
    def seam(t,x):return t+.184*(.119-abs((x+.118)%(.236)-.118))*4
    for j in range(21):
        t=-1.066+j*.107
        grid([[p(x,seam(y,x)) for x in xline] for y in np.linspace(t,t+.107,9)],pattern if j%2==0 else towel)
    for x in xline[::2]:
        y=seam(1.181,x)
        pt=p(x,y)
        rod(pt,pt+V((.011*cos(5*x),.005,-.023-.018*cos(6*x))),.0024,linen,5)
def flipflop(B,sign):
    contour=[(-.036,-.128),(-.021,-.138),(.017,-.137),(.035,-.126),(.037,-.086),(.038,-.038),(.051,.024),(.054,.087),(.04,.121),(.015,.129),(-.021,.126),(-.045,.111),(-.052,.079),(-.049,.031),(-.038,-.035),(-.037,-.08)]
    curve=spline(contour,5,True)
    def at(pt,k,z):
        x,y=pt
        pt0=B@V((k*x*sign,k*y,z+.0041*(abs(y)/.138)**5))
        # Small elastic adjustment follows the stone to timber transition.
        pt0.z+=.00018 if pt0.x>-.88 else -.00164
        return pt0
    profile=[(.004,.00003),(.456,.00003),(.958,.00003),(.998,.002),(1.,.011),(.974,.0145),(.871,.015),(.02,.0149),(.001,.0149)]
    grid([[at(pt,k,z) for pt in curve] for k,z in profile],peach,True,True,sign<0)
    for k in [-1,1]:
        C=spline([(k*.038,-.048,.012),(k*.041,-.023,.037),(k*.037,.017,.059),(k*.026,.052,.062),(.011*sign,.092,.032),(.011*sign,.092,.012)],6)
        pipe(C,.00367,seamrose,B,9)
        grid([[B@(point+V((.0008*n,.0056*n,.0022*n))) for n in (-1.,1.)] for point in C],seamrose)
def vest(B):
    # Two low-profile flotation vests, dry blue panels and black fastening straps
    fillet(B,(0,0,.273),(.338,.093,.538),.047,webbing)
    for k in [-1,1]:
        fillet(B,(k*.085,.057,.358),(.166,.062,.381),.026,bluebag)
        fillet(B,(k*.103,.017,.491),(.139,.106,.142),.039,bluebag)
        box((k*.097,.091,.477),(.063,.004,.052),labelpatch,B)
        for j in range(3):
            box((k*.103,.094,.475+j*.009),(.042,.001,.0016),carbon,B)
    for j,z in enumerate((.147,.236,.316)):
        box((0,.097,z),(.374,.01,.035),webbing,B)
        fillet(B,(.009,.109,z),(.052,.022,.039),.007,boot)
        box((0,.122,z),(.026,.006,.014),steel,B)
    pipe(spline([(-.078,-.03,.511),(-.044,-.047,.574),(.011,-.046,.581),(.076,-.024,.519)]),.008,webbing,B,8)
def folding(B):
    for i in range(6):box((0,-.203+i*.081,.748),(.676,.078,.035),maple,B)
    for sign in [-1,1]:
        for k in [-1,1]:
            beam((sign*.277,k*.205,.014),(-sign*.279,k*(.214+sign*.016),.72),.023,.026,woodseat,B)
            cyl((0,0,0),.014,.018,gold,16,B@T(0,k*.241,.369)@R(pi/2))
        box((sign*.261,0,.713),(.043,.468,.057),woodside,B)
        rod((sign*.186,-.218,.132),(sign*.186,.218,.132),.009,walnut,10,B)
def details():
    start(H)
    # Rail measured against the waterline, the step nosing and the toe strip.
    # One flange is flush on the coping, the other is on the third tread.
    y=11.451
    rail=spline([(x,y,z)for x,z in [(-.678,.00815),(-.678,.319),(-.678,.422),(-.676,.482),(-.659,.54),(-.634,.581),(-.598,.609),(-.55,.621),(-.497,.618),(-.417,.597),(-.335,.56),(-.172,.461),(-.018,.304),(.112,.086),(.197,-.153),(.233,-.414),(.233,-.616)]],10)
    # A narrow polished return, rounded but almost flat in section.
    rows=[]
    for k,a in enumerate(rail):
        d=(rail[min(k+1,len(rail)-1)]-rail[max(k-1,0)]).normalized()
        b=V((0,1,0));c=d.cross(b)
        rows.append([a+.0132*cos(t)*b+.0098*sin(t)*c for t in np.linspace(0,tau,21,endpoint=False)])
    grid(rows,pool_rail,True,True)
    for p in (rail[0],rail[-1]):
        lathe(p,[(0,-.008),(.031,-.008),(.031,-.005),(.027,-.002),(.016,.001),(.015,.005),(0,.005)],silver,33)
        for angle in (pi*.5,pi*1.5):
            cyl((p.x+.024*cos(angle),p.y+.024*sin(angle),p.z-.0016),.0023,.002,steel,10)
    finish('146 / Pool rail • upper shoe and submerged flange')
    start(H)
    # Low toe strip, dark shadow gap and edge trim on the exposed end.
    for x,w in [(-4.416,7.094)]:
        box((x,12.112,.006),(w,.031,.026),umber)
        box((x,12.094,.024),(w,.05,.012),carbon)
        box((x,12.093,.042),(w,.063,.026),walkwhite[1])
        for i in range(9):
            box((-.891-.874*i,12.093,.018),(.017,.064,.047),steel)
        box((-7.928,9.432,.019),(.072,5.326,.062),walkwhite[0])
    # timber reveal and pale stone inner ledge underneath the fixed pane
    for x in (-.612,-4.207):
        box((x,7.155,1.617),(.216,.355,3.268),stainfinish)
    box((-2.426,7.176,.216),(3.666,.287,.426),stainfinish)
    box((-2.407,7.181,2.981),(3.754,.287,.461),stainfinish)
    box((-2.382,7.19,.443),(3.518,.249,.028),dryplaster)
    for j in range(11):
        x=-.873-j*.313
        for z in (1.412,1.916):
            rod((x,7.172,z),(x,7.178,z),.01,slab,9)
    # Framing of the exterior dining table
    folding(T(-.993,7.64,0,.121))
    vest(T(-.169,7.412,.007,-.252)@R(.412))
    vest(T(-.012,7.532,.006,-.314)@R(.334))
    # Sightline between the two recliners
    shutshade(T(-3.831,9.943,0,-.171),.978)
    zfold(T(-3.019,8.942,0,.019))
    finish("146 / December • vests, draped towel, parasol and folding stand",.001)
    start(H)
    flipflop(T(-.861,10.973,0,-1.278),1)
    flipflop(T(-.915,11.104,0,-1.162),-1)
    finish("146 / Shell pink • a pair by the steps")
details()
def anglecam(name,B,p,phi,degree,lens,aspect=4/3,focus=None):
    theta=radians(phi);b=radians(degree)
    t=V((cos(theta)*cos(b),sin(theta)*cos(b),sin(b)))
    o=still(name,B,p,V(p)+t,lens,dof=focus)
    ratios[name.split(' ')[0]]=aspect
    return o
anglecam("71 08.55",H,(3.196,11.579,.562),208.445,2.476,26.324,.75,(1.522,4.3))
sky_cam=anglecam("72 09.05",H,(1.172,9.793,.582),59.82,.674,27.62,.75,(1.459,8.3))
sky_cam.rotation_euler=(sky_cam.rotation_euler.to_matrix()@R(radians(-.943),'Z').to_3x3()).to_euler()
anglecam("73 08.47",H,(1.303,9.343,.543),70.184,-4.06,27,.75,(1.637,8.3))
rain_cam=anglecam("74 Reef break",H,(-1.561,7.732,1.324),73.856,-7.73,35.423,16/9)
rain_cam.rotation_euler=(rain_cam.rotation_euler.to_matrix()@R(radians(-.449),'Z').to_3x3()).to_euler()
anglecam("75 Looking northeast",H,(-5.394,9.671,.936),179.18,-3.143,26.94)
anglecam("76 Afternoon by Hawker",K,(13.196,7.381,1.513),91.68,4.358,26.97,.75)
anglecam("77 Pool at dusk",P,(-11.84,11.657,1.673),35.48,9.557,26.93)
anglecam("78 Candle",P,(-11.313,5.723,1.228),74.763,.571,26.93,.75,(.626,8.31))
anglecam("79 Across the beach",loc(353,198,1.803),(.0,.0,1.592),173.779,16.034,26.73)
anglecam("80 By the water",loc(308,251,1.803),(.0,.0,1.466),99.31,5.266,45.62)

