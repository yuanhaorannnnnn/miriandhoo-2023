"""Floating breakfast for two. All food, trays, plates, cloth, glasses and
cutlery are modelled in local metres. No colour image of the meal is projected.
"""
group('146  /  Breakfast afloat')
breakfaststate=rng.getstate()
rng.seed(12130855)
bask=mat('PE rattan • ivory','d3d4d3',.346,0,'f8f6f2',(244,242,126),.000065)
reedmilk=mat('Reed • glazed white','dfddda',.376,0,'fffefa',(333,356,253),.000089)
coolgrey=mat("Perforated base","aeaaa6",.477)
brushed=mat("Hotel silver • spun","96969a",.276,.923,"e2e3e5",(8,8,755),.000037)
saltrock=mat("Salt flakes",'faf7f6',.499,0,'fff7eb',(261,259,143),.00017)
pepperrock=mat("Pepper • ground",'190f08',.591,0,'513823',(118,144,119),.00016)
hotplate=mat('Breakfast service / fluted porcelain','f4f1eb',.188,0,'fffdf7',(104,112,133),.000013)
bs.inputs["Coat Weight"].default_value=.279
def glassware():
    m=mat('Crystal • thick foot','f6fdff',.032)
    bs.inputs["Transmission Weight"].default_value=1.
    bs.inputs["IOR"].default_value=1.469
    ray=node('LightPath',-78,515)
    tr=node('BsdfTransparent',110,274,Color=(.922,.966,.99,1))
    mix=node('MixShader',476,68)
    link(ray,mix,0,"Is Shadow Ray");link(bs,mix,1);link(tr,mix,2)
    link(mix,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
    return m
optic=glassware()
def fruitmat(title,a,b,scale,rough=.483,relief=.00086,glaze=.017):
    m=mat(title,a,rough,0,b,(scale,scale*.93,scale*1.16),relief)
    bs.inputs['Coat Weight'].default_value=glaze
    bs.inputs['Coat Roughness'].default_value=.213
    return m
originjuice=fruitmat("Pressed orange","d96e04","ffc32f",448,.252,.000048,.138)
melonjuice=fruitmat("Watermelon juice","a81014","ed3331",432,.223,.000096,.221)
milkfoam=fruitmat("Milk • foam","e4cc9e","faf1de",696,.693,.00026)
coffee0=fruitmat("Latte","ad7945","e4c592",148,.263,.000076)
toast=fruitmat('Milk bread','d8b686','fff1cc',472,.73,.0011)
crust=fruitmat('Bread crust','975627','ca934b',191,.669,.0009)
flaky=fruitmat('Croissant • caramel','6d250c','d89042',158,.391,.00113,.232)
glazed=fruitmat('Croissant • egg glaze','832d0d','e89a46',131,.333,.00171,.284)
pastrypale=fruitmat('Laminated dough','b56a35','efc171',252,.447,.00091)
darkpastry=fruitmat('Pain au chocolat','391405','8e4018',259,.339,.00057,.136)
watermelon=fruitmat('Watermelon','bf1725','fa5b52',287,.414,.00045,.124)
pitaya=fruitmat('Dragonfruit','7b0233','ef1264',246,.369,.000616,.213)
freshpine=fruitmat('Pineapple','dbaa49','ffed9c',171,.414,.00087,.161)
honeydew=fruitmat("Honeydew","b4c161","f5f6c1",125,.318,.00039)
seed=mat('Fruit seeds','210d08',.44)
apricot=mat("Apricot conserve","8e4205",.193)
berry=mat("Cassis jam","260911",.206)
compote=mat("Strawberry conserve","660e0b",.192)
paleegg=fruitmat("Pan-crisped white","d6c395","fffceb",163,.43,.00134,.21)
yolk=fruitmat("Yolk • amber","df6800","ffb422",81,.283,.00049,.376)
browning=fruitmat("Crisp edge","8a3212","d68530",449,.462,.00123,.141)
hashb=fruitmat("Rösti • golden","7b320b","de8931",239,.478,.00233,.09)
veal=fruitmat("Grilled sausage","a17048","edcc90",142,.507,.00079,.106)
streaky=fruitmat("Rashers • grilled","4e160c","a74926",161,.392,.00113,.176)
fatty=fruitmat("Rashers • pale","a35232","e5ad84",229,.431,.00089,.195)
teatowel=spun('Breakfast • damask','d4cfc6','fcfbef',557)
hem=spun('Napkins • woven beige','ae9a77','c7b598',477)
def oval(B,p,dims,m,n=15):
    x,y,z=p;rx,ry,rz=dims
    lathe((x,y,z),[(rx*cos(t),rz*sin(t)) for t in np.linspace(-pi/2,pi/2,n//2+2)],m,n,B,ry/rx)
def boundary():
    # The two slightly asymmetrical lobes blend into straight sides with a soft point.
    controls=[(0,-.394),(.016,-.385),(.142,-.281),(.291,-.155),(.397,-.05),(.439,.063),(.43,.164),(.377,.251),(.303,.302),(.225,.325),(.135,.324),(.038,.285),(0,.263),(-.035,.284),(-.131,.318),(-.23,.325),(-.307,.302),(-.389,.241),(-.432,.146),(-.442,.046),(-.405,-.051),(-.299,-.156),(-.121,-.297),(-.017,-.384)]
    cr=spline(controls,18,True)
    L=arclen(cr+[cr[0]])
    n=196
    pts=[interp(cr+[cr[0]],L,L[-1]*j/n) for j in range(n)]
    return pts
def ripple_mat():
    m=mat("Meniscus / reflected sky","f5fcff",.047,.96)
    f=node("Fresnel",-192,273,IOR=1.333)
    tr=node("BsdfTransparent",166,376,Color=(.988,1,1,1))
    mx=node("MixShader",468,276)
    link(f,mx,0);link(tr,mx,1);link(bs,mx,2)
    link(mx,next(o for o in nt.nodes if o.type=="OUTPUT_MATERIAL"),0)
    return m
meniscus=ripple_mat()
def basket():
    points=boundary();n=len(points);dh=.01225
    along=[(points[(i+1)%n]-points[i-1]).normalized() for i in range(n)]
    def at(t,z,r=0):
        j=math.floor(t);k=t-j
        a=points[j%n].lerp(points[(j+1)%n],k)
        d=along[j%n].lerp(along[(j+1)%n],k)
        q=a+V((d.y,-d.x))*(r+.026*(z-.05))
        return V((q.x,q.y,z))
    def hole(t,h):
        p=points[round(t)%n]
        return abs(p.x)>.39 and .024<p.y<.142 and .0661<h<.1264
    start()
    # Watertight float below the mesh, with a shadow gap for the woven tray.
    grid([[at(k,z,r) for k in range(n)] for z,r in [(-.067,-.027),(-.042,-.013),(.021,-.008),(.046,-.009)]],coolgrey,True,True)
    for z,r in [(-.067,-.027),(.039,-.014)]:
        add([at(k,z,r) for k in range(n)], [tuple(range(n))[::1 if z>0 else -1]],coolgrey)
    finish("Floating basket / Float")
    start()
    # A narrow upturned water surface at the contact line. Lapping displacement
    # is strongest at the rim, damping out into the pool plane.
    grid([[at(k,.0183+zz+max(0.,.0032*(1-rr/.071))*sin(k*.786+rr*64),rr) for k in range(n)] for rr,zz in [(-.002,.0091),(.004,.0056),(.013,.0014),(.023,.0025),(.039,.0017),(.056,.0003),(.069,-.0024)]],meniscus,True,True,True)
    finish("Floating basket / Contact ripple")
    start()
    # Vertical stakes and lateral bands pass alternately in front of one another.
    for j in range(16):
        z=-.034+j*dh
        strip=[]
        for i in range(4*n+1):
            t=i/4
            if hole(t,z):
                if len(strip)>1:grid(strip,reedmilk,True,True)
                strip=[];continue
            rad=.00241*cos(pi*(t+j))
            strip.append([at(t,z+dz,rad+dr) for dz,dr in [(-.00584,-.00112),(-.00584,.00026),(-.00511,.001234),(.00491,.00124),(.00586,.00014),(.00587,-.00103)]])
        if len(strip)>1:grid(strip,reedmilk,True,True)
    for j in range(n):
        strip=[]
        for i in range(65):
            k=i/4;z=-.036+dh*k
            if hole(j,z):
                if len(strip)>1:grid(strip,bask,True,True)
                strip=[];continue
            r=-.00261*cos(pi*(j+k))
            strip.append([at(j+t,z,r+dr) for t,dr in [(-.387,-.00114),(-.393,.0004),(-.34,.00116),(.338,.00118),(.386,.0003),(.39,-.00112)]])
        if len(strip)>1:grid(strip,bask,True,True)
    for side in (-1,1):
        pts=[i for i,p in enumerate(points) if hole(i,.098) and p.x*side>0]
        if not pts:continue
        for h in (.062,.129):
            pipe([at(t,h,.001) for t in np.linspace(pts[0]-.433,pts[-1]+.444,24)],.0045,bask,n=8)
        for t in [pts[0]-.48,pts[-1]+.46]:
            pipe([at(t,h,.0) for h in (.063,.13)],.0045,bask)
    pipe([at(t,.159,.0006) for t in range(n)],.00689,reedmilk,n=12,loop=True)
    for i in range(2*n):
        pipe([at(i/2+.34*a/tau,.1587+.00683*sin(a),.0072*cos(a)) for a in np.linspace(0,tau,11)],.00091,bask,n=5)
    finish("Floating basket / Bound rim, stake and strip weave")
    start()
    # The horizontal lattice remains visible between the jars and the dishes.
    def cut(axis,q):
        p=[a[:][::1 if axis==0 else -1] for a in points]
        return sorted(y0+(q-x0)*(y1-y0)/(x1-x0) for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1]) if (q<x0)!=(q<x1))
    pitch=.0126
    for a in (0,1):
        for j in range(-35,36):
            u=j*pitch
            xs=cut(a,u)
            for i in range(0,len(xs)-1,2):
                low=xs[i]+.002;high=xs[i+1]-.002
                if high<low:continue
                rows=[]
                for v in np.linspace(low,high,ceil((high-low)/pitch*3)+1):
                    z=.076+(.00163 if a==0 else -.00163)*cos((j+v/pitch)*pi)
                    rows.append([(u+t,v,z+dz) if a==0 else (v,u+t,z+dz) for t,dz in [(-.0053,-.001),(-.00531,.0),(-.0044,.00128),(.00487,.00128),(.0054,.0),(.0054,-.001)]])
                grid(rows,bask,True,True)
    p=at(2*n-24,.083,.005)
    d=along[-24]
    C=T(*p,atan2(d.y,d.x))
    fillet(C,(0,-.0009,0),(.052,.004,.026),.0013,gold)
    for x in [-.021,.021]:
        rod((x,-.003,0),(x,-.0045,0),.0014,brushed,8,C)
    for k in range(5):box(((k-2)*.0059,-.0034,.0),(.0025,.0012,.0077),umbraw,C)
    finish("Floating basket / Woven tray and brass plate")
def dish(B,r=.106):
    lathe((0,0,0),[(0,.004),(r*.47,.003),(r*.526,.0),(r*.567,.0),(r*.61,.004),(r*.781,.0065),(r*.966,.0197),(r,.0215),(r,.0232),(r*.973,.024),(r*.861,.016),(r*.731,.01),(r*.51,.0082),(.001,.0082)],hotplate,72,B)
    lathe((0,0,0),[(r*.95,.0225),(r*.966,.0234),(r*.969,.0237)],milk,72,B)
    for j in range(72):
        a=j*tau/72
        rod((r*.795*cos(a),r*.795*sin(a),.0127),(r*.939*cos(a),r*.939*sin(a),.0216),.00033,hotplate,4,B)
def goblet(B,latte,m):
    if latte:
        lathe((0,0,0),[(.0,.0021),(.019,.0022),(.025,.0),(.031,.002),(.032,.004),(.031,.007),(.024,.009),(.023,.012),(.026,.021),(.035,.111),(.039,.145),(.039,.152),(.038,.154),(.036,.154),(.035,.144),(.032,.11),(.023,.027),(.02,.016),(.0,.015)],optic,58,B)
        line0=spline([(.028,0,.112),(.043,0,.106),(.055,0,.084),(.056,0,.069),(.053,.0,.05),(.046,0,.038),(.026,0,.03)],8)
        pipe(line0,.0041,optic,B,12)
        lathe((0,0,0),[(0,.016),(.02,.016),(.023,.027),(.032,.11),(.0344,.136),(.032,.138),(0,.138)],coffee0,48,B)
        lathe((0,0,.135),[(0,0),(.0348,.0),(.0356,.009),(.0332,.013),(.029,.014),(.022,.012),(0,.014)],milkfoam,56,B)
        for j in range(93):
            a=U(0,tau);r=U(.0,.034)
            v=U(.00028,.00161)
            oval(B,(r*cos(a),r*sin(a),.148+U(-.0007,.0009)),(v,v,.00091),milkfoam if j%3 else coffee0,5)
    else:
        lathe((0,0,0),[(0,.0021),(.028,.0022),(.031,.0),(.034,.0011),(.034,.004),(.0347,.089),(.0342,.091),(.0327,.091),(.0323,.089),(.0318,.013),(.028,.01),(.0,.009)],optic,56,B)
        lathe((0,0,0),[(0,.01),(.029,.01),(.0318,.013),(.0322,.072),(.0318,.073),(.03,.072),(.002,.0718),(.0,.0718)],m,56,B)
        fresh_glass(B,m)
        for j in range(61):
            a=U(0,tau);r=.03441;v=U(.00039,.00108)
            oval(B,(r*cos(a),r*sin(a),U(.012,.076)),(v,v,v*1.37),optic,5)
def grind(B,col):
    lathe((0,0,0),[(.0,.0),(.029,.0),(.032,.003),(.032,.017),(.029,.052),(.025,.055),(.022,.06)],brushed,52,B)
    lathe((0,0,0),[(.027,.05),(.019,.091),(.017,.11),(.018,.14),(.024,.166),(.026,.168),(.022,.172),(.014,.14),(.014,.095),(.023,.05)],optic,48,B)
    cyl((0,0,.102),.0029,.161,silver,14,B)
    lathe((0,0,0),[(.027,.16),(.028,.162),(.031,.213),(.033,.215),(.032,.219),(.009,.22),(.009,.223),(.0,.224)],brushed,54,B)
    for k in (.018,.049,.164,.214):lathe((0,0,k),[(.029,.0),(.032 if k!=.049 else .029,.001)],silver,42,B)
    for j in range(23):
        z=.053+j*.00403
        r=.0119+.0096*((z-.113)/.068)**2
        for i in range(8):
            a=i*2.399+j*3.88
            v=U(.0017,.0037);d=r*U(.69,1.016)
            oval(B,(d*cos(a),d*sin(a),z+U(-.002,.002)),(v,v*.88,v*1.07),col,6)
def preserve(B,m):
    lathe((0,0,0),[(0,.0),(.016,.0),(.019,.002),(.019,.033),(.018,.036),(.016,.037)],m,28,B)
    lathe((0,0,0),[(.0191,.0045),(.01921,.0054),(.01921,.028),(.0191,.029)],news,36,B)
    cyl((0,0,.038),.0193,.0069,brushed,38,B)
    cyl((0,0,.0417),.014,.00063,news,40,B)
    for j in range(4):pipe([(.0193*cos(a),.0193*sin(a),.009+j*.0034) for a in np.linspace(4.4-.511,4.4+.531,9)],.00039,umber,B,4)
    cyl((0,0,.0423),.0061,.00041,m,16,B)


part('menu')
def breakfast():
    global float_root
    basket()
    start()
    # fruit, bread, two breakfast plates
    for i,j,r in [(-.214,.149,.121),(.21,.154,.116),(-.124,-.078,.104),(.122,-.076,.104)]:
        dish(T(i,j,.079),r)
    for k in (-1,1):
        goblet(T(k*.326,.021,.079,pi if k<0 else -.032),True,coffee0)
        goblet(T(k*.056,.059,.079),False,originjuice if k<0 else melonjuice)
        grind(T(k*.043,.237,.079),saltrock if k<0 else pepperrock)
    for i,m in enumerate((berry,apricot,compote)):
        preserve(T(-.237+i*.045,.019,.079,.084*i),m)
    finish("Floating basket / Two lattes, juices, condiments")
    platefood()
    napkinrolls()
    float_root=obj("146 • Floating breakfast",None);float_root.empty_display_type='CIRCLE';float_root.empty_display_size=.461
    for o in list(coll.objects):
        if o!=float_root:o.parent=float_root
    float_root.matrix_world=H@T(1.864,10.917,-.041,radians(132.87))
    B=H@T(1.864,10.917,-.041,radians(132.87))
    still("81 On the tray",B,(.387,-1.196,.591),(-.017,.028,.164),41,(0,-.052),(1.336,8))
    still("82 Juice",B,(-.402,-.421,.36),(.0,.048,.157),58,(0,-.041),(.624,8))
    ratios['81']=1.5
breakfast()
rng.setstate(breakfaststate)

