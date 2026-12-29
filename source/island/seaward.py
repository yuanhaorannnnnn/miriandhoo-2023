"""The wooden frame, mooring and low green horizon looking north from the beach."""
group("North beach / Heart and tender")
coastseed=rng.getstate()
rng.seed(15122023)
natural=measured("Carved timber / heart","plywood",(1.104,.142,.513),(.001,.249,.868),"492511","946637",.554,.00071,(.161,.228))
driftgold=mat("Satin lettering / brass","68421d",.36,.48,"b88e51",(10,11,13),.00077)
bootstripe=mat('Launch • navy','081527',.22,.191)
fibreglass=mat("Launch • ivory",'f0eeeb',.213,.086)
lifebelt=mat("Mooring / safety orange","e55626",.369)
def craft(B,scale=1.):
    # Longitudinal section with raised bow, flared chines, a console and a light sun top.
    start(B@Matrix.Scale(scale,4))
    pts=[(-3.476,.692,-.281,.625),(-3.089,1.156,-.456,.768),(-2.619,1.184,-.502,.739),(.115,1.207,-.525,.778),(1.577,1.086,-.373,.817),(2.477,.824,-.291,.884),(3.043,.454,.084,.977),(3.678,.053,.931,1.066)]
    rows=[]
    for y,w,b,h in pts:
        rows.append([(x*w,y,b+(h-b)*z) for x,z in [(-.897,.874),(-1,1),(-1,.81),(-.797,.312),(.0,.0),(.797,.312),(1,.81),(1,1),(.897,.874)]])
    grid(rows,bootstripe,False)
    for sign in (-1,1):
        grid([[(sign*w*x,y,h+z) for x,z in [(.736,-.053),(.861,.038),(1.014,.054),(1.019,-.049)]] for y,w,b,h in pts],fibreglass)
        pipe([(sign*(w-.042),y,h+.061) for y,w,b,h in pts],.021,steel)
        for j in (-1,1):
            rod((.732*sign,j*.616,.529),(.741*sign,.533*j-.293,2.471),.037,steel,11)
        fillet(I,(.59*sign,-1.873,.672),(.636,.721,.153),.064,seatpad)
        fillet(I,(.465*sign,-3.427,.273),(.528,.622,1.096),.146,carbon)
        box((sign*.468,-3.572,.515),(.551,.356,.109),scarlet)
        pipe([(sign*.891,1.594,.863),(sign*.836,1.961,1.11),(sign*.345,2.72,1.167),(.0,3.458,1.158)],.0158,steel)
        for y in (-2.215,.964):
            cyl((1.23*sign,y,.482),.115,.496,fibreglass,18)
            pipe([(1.214*sign,y,.775),(1.149*sign,y,.897),(.926*sign,y,.722)],.009,ropehemp)
    grid([[(w*k*.904,y,h-.231) for k in (-1,1)] for y,w,b,h in pts],fibreglass,False)
    box((.0,-.034,1.029),(1.047,.816,.914),fibreglass)
    box((.0,.27,1.161),(.898,.361,.214),carbon)
    box((.0,.358,1.698),(1.092,.041,.569),window,T()@R(.062))
    fillet(I,(0,-.222,2.492),(1.889,1.841,.147),.066,bootstripe)
    rod((0,-.431,2.57),(.0,-.461,2.969),.011,steel)
    cyl((.0,-.462,2.966),.037,.113,powder)
    return finish("Lagoon / Mooring and launch",.002)
northcamera=loc(308,251,0,radians(9.87))
def memoryheart():
    origin=northcamera@T(-.134,10.286,0)
    p=N.inverted()@origin.translation
    origin.translation.z=level(p)-.032
    start(origin)
    controls=[(.0,0,.007),(.181,.0,.242),(.428,.0,.528),(.715,.0,.768),(.895,0,.952),(.985,0,1.215),(.973,0,1.482),(.861,0,1.711),(.687,0,1.857),(.437,0,1.887),(.211,0,1.788),(.0,0,1.579)]
    for sign in (-1,1):
        points=spline([(sign*x,y,z) for x,y,z in controls],8)
        sections=[]
        for i,p in enumerate(points):
            tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            n=V((-tangent.z,0,tangent.x))
            row=[p+n*k+V((0,d,0)) for k,d in [(-.039,-.089),(.039,-.089),(.039,.089),(-.039,.089)]]
            sections.append(row)
        grid(sections,natural,False,True)
        for j in (0,1):pipe([pts[j] for pts in sections],.004,teakcut,n=6)
        beam((.044*sign,.017,.018),(.658*sign,.017,.499),.045,.124,natural)
        beam((.658*sign,.017,.499),(.549*sign,.017,.632),.044,.124,natural)
        for u,z in [(.043,.066),(.621,.469),(.589,.687)]:
            rod((u*sign,-.093,z),(u*sign,-.103,z),.0082,gold,10)
    for x in [-.187,.187]:box((x,.0,.621),(.047,.118,.057),natural)
    box((0,.0,.656),(1.247,.273,.037),teakcut)
    box((.0,.0,1.955),(1.431,.161,.034),teakcut)
    for x in [-.57,.57]:box((x,0,1.909),(.062,.068,.086),gold)
    finish("North beach / Heart • curved frame",.0031)
    global mark_origin
    mark_origin=origin.copy()
    part("letters")
    still("86 Timber and sand",origin,(2.516,-5.418,1.208),(-.204,.0,1.134),37)
memoryheart()
def ocean_bearing():
    # The small island is a distant silhouette, not a claim of cadastral identity.
    B=northcamera@T(98.42,1022.,0,-.039)
    start(B)
    grid([[(r*cos(a),.523*r*sin(a),h+.211*sin(a*9)) for a in np.linspace(0,tau,73,endpoint=False)] for r,h in [(97,-32.),(92,-2.6),(85,.032),(79,1.113),(67,2.413),(.001,2.474)]],coralstone,True,True)
    finish("Offshore / Sand cay")
    for j in range(322):
        a=U(0,tau);r=U(.041,1)
        x=r*cos(a)*85;y=r*sin(a)*32
        brush_in(B@T(x,y,1.02,a*3.24),pick(["Calophyllum / 1","Calophyllum / 2","Coconut / 3","Calophyllum / 4"]),U(1.19,1.83)*(1.412-r*.279),"Offshore / Trees")
    global small_launch
    small_launch=craft(northcamera@T(-18.071,62.874,0,-pi/2+.167),.894)
    small_launch.name='Lagoon / North launch' 
    craft(arrival@T(-10.14,2.93,0,-.241),1.071)
    for y in [4.61,-1.773]:craft(arrival@T(-18.513,y+9.141,0,.28),.684)
    start(northcamera)
    for x,y in [(-51.847,151),(36.283,153.19),(-28.41,132.81),(43.738,149)]:
        lathe((x,y,.0),[(.065,-.186),(.236,-.061),(.247,.085),(.189,.196),(.064,.25),(.002,.26)],lifebelt,22)
    finish("Offshore / Buoys")
ocean_bearing()
# The outboard dive jetty, with a landing face that sits to the right of the heart.
q=V(xy(358,211));r=V(xy(329,138))
boardwalk([q,r],3.263,{},rail=False)
A=N@T(*r,2.20,.268)
start(A)
for i in range(63):box((i*.156-4.876,0,-.051),(.15,8.136,.106),pierboards[i%4])
for i in [-1,1]:
    for x in [-4.475,-1.58,1.489,4.511]:
        cyl((x,i*3.49,-2.859),.162,5.53,ironbark,13)
        box((x,0,-.252),(.227,7.991,.225),walnut)
        box((x,i*3.76,.362),(2.452,.438,.571),teakcut)
finish('Dive pier / Timber landing')
rng.setstate(coastseed)

