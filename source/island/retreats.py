"""Heavenly Spa and The Pearl: distinct eave, end glazing, seaward terrace and truss geometry."""
sliver=mat("Steel truss • graphite brown","1c1a18",.336,.32)
frost=mat("Spa • linen screens","bdb7ab",.632,0,"dfddcc",(52,36,14),.00114)
greenpane=glassmat("Spa • sea-facing glass","eef8f3",.052,1.48,(.792,.919,.917))
goldbar=mat("Bar • grass weave","8f542e",.451,0,"c38442",(117,118,3),.0112)
def bowroof(B,span,depth,low,rise,over,title,bracing=False):
    start(B)
    w=span*.5
    def q(t,v,dr=.0):
        a=t*pi*.5
        # Elliptic barrel with a lifted extremity. The edges sweep out over the terrace.
        width=w+dr
        ext=over*cos(a)**2
        return V((width*sin(a),v*(depth*.5+ext),low+(rise+dr)*cos(a)+(.133+.14*over)*v**4*cos(a)))
    grid([[q(t,v,-.071) for t in np.linspace(-1.,1.,58)] for v in np.linspace(-1,1,26)],woodwrap,True)
    for v in (-1,1):
        grid([[q(t,v,r) for t in np.linspace(-1,1,82)] for r in [-.184,-.05,.034]],sliver,True)
        pipe([q(t,v,-.061) for t in np.linspace(-1,1,78)],.068,sliver,n=9)
    for i in [-1,1]:
        pipe([q(i,v,.0) for v in np.linspace(-1,1,23)],.068,walnut)
    rows=round(depth/.38)
    for sign in (1,-1):
        for j in range(34):
            t0=sign*j/34;t1=sign*(j+1)/34
            for i in range(rows+1):
                v0=max(-1,-1+(i-.5*(j%2))*2/rows)
                v1=min(1,-1+(i+1-.5*(j%2))*2/rows)
                if v1<=v0:continue
                grid([[q(t,v,k) for v in [v0,v1-.000075]] for t,k in [(t0,-.004),(t1,U(.027,.039)),(t1,-.026)]],pick(fibre),False)
    finish(title+" / Projecting double skin")
    start(B)
    for v in np.linspace(-1,1,round(depth/2.773)+1):
        grid([[q(t,v+d,r) for d,r in [(-.004,-.067),(-.004,-.233),(.004,-.233),(.004,-.067)]] for t in np.linspace(-1,1,66)],sliver,True,True)
    if bracing:
        vs=np.linspace(-1,1,13)
        ts=np.linspace(-1,1,11)
        for t in ts:pipe([q(t,v,-.171) for v in vs],.076,sliver)
        for j in range(len(vs)-1):
            for k in range(len(ts)-1):
                a=q(ts[k],vs[j],-.212);b=q(ts[k+1],vs[j],-.212)
                c=q(ts[k],vs[j+1],-.212);d=q(ts[k+1],vs[j+1],-.212)
                beam(a,d,.133,.154,carbon);beam(b,c,.133,.154,sliver)
                rod(a,a+V((0,.0,-.071)),.089,zinc,6)
    finish(title+" / Arch ribs and trusses")
def spa_house(B):
    group("Resort  /  Heavenly Spa")
    pier_bow(B,10.86,37.19,1.053,.664,deckwood,False)
    bowroof(B,12.01,36.78,3.118,1.655,2.87,"Spa",False)
    start(B)
    box((0,0,.064),(10.781,37.261,.109),slab)
    # The landward side contains timber-clad service rooms. The north side is a glazed gallery.
    for y in np.linspace(-18.393,18.393,9):
        for sign in (-1,1):
            box((4.667*sign,y,1.631),(.163,.164,3.154),oak)
        if abs(y)<12.88:
            box((0,y,1.647),(8.726,.17,3.157),plaster)
    for i,y in enumerate(np.linspace(-18.32,18.32,43)):
        for sign in [-1,1]:
            x=sign*4.581
            if sign>0 and -13.146<y<10.67:
                box((x,y,1.687),(.123,.901,3.144),walnut if i<20 else plaster)
                if i>20:
                    for k in range(9):box((x+.064,y-.419+.099*k,1.668),(.057,.049,3.088),woodseat)
            else:
                grid([[(x,v,h) for v in (y-.435,y+.435)] for h in (.077,3.218)],greenpane)
                box((x,y-.433,1.629),(.052,.028,3.197),steel)
                if i%5!=1 and abs(y)<11.77:
                    for k in range(6):cyl((x-.31*sign,y-.352+k*.14,1.651),.094,3.15,frost,9)
    for sign in [-1,1]:
        box((sign*4.563,-.147,3.19),(.248,37.323,.284),oak)
        for h in (.19,.31,.438,.549):box((sign*5.427,0,h),(.038,37.256,.059),teakcut)
        for y in np.linspace(-18.192,18.192,32):box((sign*5.412,y,.309),(.062,.067,.687),teakcut)
    for side in [-1,1]:
        y=18.391*side
        for j in range(8):
            x=-4.589+j*1.147
            grid([[(u,y,z) for u in [x,x+1.138]] for z in (.097,3.326)],greenpane)
            box((x,y,1.669),(.036,.058,3.193),steel)
        box((0,y,3.667),(9.371,.363,.741),woodwrap)
        for j in [-1,1]:box((4.613*j,y,1.713),(.166,.172,3.251),plaster)
    for j in [1,-1]:
        for k in range(4):
            x=j*(.691+k*1.119)
            box((x,15.883,.321),(.976,1.841,.413),walnut)
            fillet(I,(x,15.883,.558),(.96,1.806,.122),.042,seatpad)
            fillet(T(x,15.039,.722)@R(-.706),(0,0,0),(.87,.572,.112),.042,frost)
    box((0,0,3.3),(9.291,36.764,.134),woodwrap)
    finish('Spa / Glass curtain, treatment divisions and outlook')
    # Annex and timber walkway seen from the water on the villa side.
    start(B)
    box((8.274,-5.861,-.114),(6.349,9.987,.237),deckwood[1])
    box((8.138,-5.784,1.886),(6.137,8.759,3.815),teakcut)
    for sign in [-1,1]:
        for x in np.arange(5.246,11.383,.096):
            box((x,-5.824+4.397*sign,1.94),(.079,.106,3.871),pick([teakcut,oaklight]))
        for y in [-9.621,-6.02,-1.879]:cyl((8.477+sign*2.52,y,-2.563),.159,5.161,ironbark)
    for y in np.arange(-10.163,-1.382,.094):box((11.243,y,1.961),(.097,.07,3.922),teakcut)
    box((11.318,-5.802,1.838),(.076,2.668,2.251),walnut)
    for y in (-10.238,-1.438):
        box((7.963,y,3.882),(6.741,.144,.143),walnut)
    finish("Spa / Timber projecting room")
    for y in [-16,16]:softbox(B,(0,y,3.104),(0,y,.4),6.24,4.028,293,(1,.816,.565))
    still("64 Eaves",B,(-19.462,30.631,1.98),(-.493,9.52,1.82),30)
    still("65 Five rooms",B,(51.816,12.426,2.121),(.0,-.91,1.58),35)
def pearl_house(B):
    group("Resort  /  The Pearl")
    pier_bow(B,12.206,20.188,5.436,4.843,deckwood,True)
    bowroof(B,11.098,19.912,3.419,2.214,3.358,'Pearl',True)
    start(B)
    for sign in [-1,1]:
        x=5.294*sign
        for y in np.linspace(-9.92,9.92,10):
            z=.897
            for d in [-1,1]:
                if abs(y+d*1.121)>10.416:continue
                beam((x,y,.017),(x+sign*.221,y+d*1.117,3.467),.126,.147,sliver)
                beam((x,y,3.472),(x-sign*.118,y+d*.969,.127),.137,.137,sliver)
            box((x,y,.723),(.321,.276,1.419),carbon)
            for j in [-1,1]:box((x+j*.053,y-.147,1.096),(.028,.014,.236),gold)
        box((x,0,3.34),(.281,19.972,.212),walnut)
        for y in np.linspace(-9.23,9.231,34):
            # warm lanterns at the joints
            cyl((sign*5.177,y,.928),.032,.169,emit,9)
        # Woven screen along the curved bow and outside lounge.
        for t in np.linspace(0,1.568,88):
            yy=10.046+5.453*sin(t);xx=6.088*cos(t)*sign
            box((0,0,.228),(.062,.161,1.977),teakcut,T(xx,yy,0,-sign*t))
    for j in range(11):
        B0=T(4.932*cos((j+1)*pi/12),10.024+4.501*sin((j+1)*pi/12),.0,pi+(j-5)*.26)
        fillet(B0,(0,0,.239),(1.202,1.141,.441),.109,seatpad)
        fillet(B0,(0,-.413,.719),(1.196,.196,.645),.079,linen)
        if j%2==0:
            fillet(B0@T(.236,-.195,.613,.281)@R(.344),(0,0,0),(.381,.181,.381),.062,aloe)
            wicker(B0@T(.286,1.552,.013,pi+.151),False,weave)
    finish("Pearl / V trusses and scalloped ocean seating")
    start(B)
    # Visible service bar and the 38 seats facing the water
    box((0,-3.441,.491),(3.342,8.187,.987),walnut)
    box((0,-3.441,1.055),(3.417,8.279,.138),goldbar)
    box((0,-3.441,1.156),(3.616,8.452,.113),slate)
    box((0,-6.867,2.144),(3.023,1.163,2.497),walnut)
    for k in [-1,1]:
        for y in np.arange(-7.381,.581,.089):box((k*1.689,y,.494),(.058,.067,.954),goldbar)
        box((k*1.714,-3.432,.894),(.018,8.074,.037),nightglow)
    for i in range(28):
        x=U(-1.404,1.418);y=U(-6.014,-4.618)
        lathe((x,y,1.21),[(.039,0),(.036,.157),(.014,.203),(.012,.274)],pick([jade,gold,umber]),10)
    for k in [-1,1]:
        for i in range(7):
            y=-6.604+i*2.491;x=k*3.71
            box((x,y,.749),(.914,1.026,.076),maple)
            box((x,y,.369),(.163,.192,.752),walnut)
            for sig in (-1,1):
                chair_at(T(x,y+.715*sig,.001,pi if sig>0 else 0),False,False)
                cyl((x,y+.292*sig,.806),.129,.038,milk,20)
            cyl((x,y,.891),.068,.205,cove,16)
            cyl((x,y,3.714),.006,1.942,carbon,8)
            lathe((x,y,2.921),[(.094,-.198),(.249,.087),(.051,.178)],weave,21)
            cyl((x,y,2.841),.119,.144,emit,22)
        for i in range(5):
            C=T(2.14*k,-6+i*1.176,0,pi*.5*k)
            cyl((0,0,.421),.055,.842,walnut,14,C)
            cyl((0,0,.823),.261,.097,weave,26,C)
            cyl((0,0,.052),.236,.043,sliver,24,C)
    for i in range(3):
        x=(i-1)*2.994
        box((x,6.698,.722),(1.886,.955,.087),oaklight)
        for k in (-1,1):
            box((x+k*.759,6.698,.365),(.091,.884,.711),walnut)
    finish("Pearl / Warm counters and pendants")
    for y in [-5,1.8,8.41]:softbox(B,(0,y,4.931),(0,y,.484),6.961,5.046,153,(1,.671,.411))
    still("66 The bow",B,(14.249,22.948,2.459),(.034,5.439,1.624),31)
    still("67 Tables and trusses",B,(3.103,10.117,1.391),(-.816,-6.321,2.295),22)
spa_house(spahouse)
pearl_house(pearl)

