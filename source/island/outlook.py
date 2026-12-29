"""Lived-in outdoor courts. Shared shells, different screens and porch lamps.
These are the exterior views of the other villas, not unrelated rooms.
"""
group("Outside  /  The other sun decks")
outseed=rng.getstate()
rng.seed(236007)
def nextdoor():
    start()
    # Keep towel folds, beads on the entry shower and rail sleeving editable.
    zfold(I)
    towelmesh=finish("Chevrons / Throw")
    start()
    shutshade(I)
    folded=finish("Checked shade")
    start()
    awning(I,1.73)
    unfurled=finish("Open shade")
    start()
    folding(I)
    luggage=finish("Slatted stand")
    start()
    shared_rail=next(o for o in s.objects if o.name.startswith("146 / Pool rail"))
    for i in range(3):
        box((-4.421,12.104,.006+.013*i),(7.134,.074,.022),walkwhite[1])
    box((-7.926,9.462,.013),(.068,5.236,.041),walkwhite[2])
    for x in (-3.821,-1.756):
        box((x,1.154,2.137),(.226,.166,.087),walnut)
        box((x,1.053,2.124),(.114,.059,.046),cove)
        lathe((x,1.055,2.113),[(.036,.023),(.034,.003),(.049,-.01)],powder,10)
    for z in (1.117,1.404):
        cyl((0,0,0),.024,.125,zinc,13,T(-2.392,1.266,z)@R(pi/2))
    rod((-2.392,1.183,1.027),(-2.392,1.183,1.498),.014,steel)
    for k in range(2):
        cyl((-2.177,1.141,1.736+.046*k),.019,.027,steel,12)
    railmesh=finish("Rails / Courtesy lighting")
    curtains=[]
    for k in range(5):
        start()
        for i,(x1,x2) in enumerate([(-7.811,-4.397),(-4.218,-.711),(-.426,3.756),(4.002,7.774)]):
            w=x2-x1
            closed=U(.179,.282) if k==0 else U(.259,.85) if k<4 else .99
            lft=U(.231,.797)
            for sign,a in [(1,lft),(-1,1.-lft)]:
                count=max(int(w*a*closed/.032),12);r=U(.0,6.282)
                points=[]
                for j in range(9):
                    z=.028+j*.356
                    row=[]
                    for n in range(count+1):
                        u=n/count
                        x=(x1 if sign==1 else x2)+sign*u*w*closed*a+.013*cos(n*1.08+z+r)
                        y=6.499+.057*cos(.988*n+.3*sin(z+r+u))+.032*cos(n*.477+u*z+r)
                        row.append((x,y,z-.0125*sin(.714*n)*exp(-j)))
                    points.append(row)
                grid(points,linen if i%2 or k==3 else drape2)
        curtains.append(finish("Screen • variation "+str(k+1)))
    for idx,arr in enumerate(water_transforms):
        for i,B in enumerate(arr):
            tag=('W%02d'%(i+1) if idx else str(145-i))+" / "
            relative_copy(railmesh,B,coll,tag+'Rail and entrance')
            relative_copy(shared_rail,B,coll,tag+'Pool rail')
            relative_copy(pick(curtains),B,coll,tag+'Sheers')
            if i%6!=4:
                proto=folded if i%7 in (1,3,4) or (not idx and i==0) else unfurled
                C=B@T(-3.817+U(-.079,.079),9.917+U(-.114,.226),.0,U(-.27,.17))@Matrix.Scale(U(.888,1.019),4)
                relative_copy(proto,C,coll,tag+"Sun canopy")
            if i%4!=1:
                relative_copy(towelmesh,B@T(-3.817+pick([-.784,.784]),8.934,0,U(-.038,.049)),coll,tag+'Towel')
            if i%4 in (2,0):
                relative_copy(luggage,B@T(-1.098,7.531,.006,U(-.029,.204)),coll,tag+'Walnut stand')
            glow(B,(-2.711,.673,1.834),U(5.9,13.74),(1.,.679,.346),.39)
            if i%4!=1:glow(B,(-1.482,5.568,2.215),U(62.8,156.3),(1.,.629,.358),.74)
            # Indirect spill at the main step
            glow(B,(-2.713,-2.743,.142),7.924,(1.,.661,.35),.211)
    for i,B in enumerate(beachanchors):
        tag="Court %02d / "%(i+1)
        if i%5!=1 and i not in [24,25,40]:
            relative_copy(towelmesh,B@T(1.654+pick([-.677,.677]),4.463,.374,-.104),coll,tag+"Towel")
        if i%7 in (1,3,4,6):glow(B,(.374,-7.061,1.78),U(6.3,16.5),(1.,.663,.379),.36)
        if i%5 in (1,2,3):glow(B,(.0,3.729,2.893),U(6.44,29.622),(1.,.694,.371),.52)
        # Trellised vines and height variation also close the view from adjacent suites.
        for j in [1,-1]:
            for k in range(4):
                q=N.inverted()@B@V((j*(courts[i][4]+.358),3.183+1.821*k,0))
                if within(N@q):continue
                p=V(q[:2]);z=level(p)
                if z<.957 or level(p,trail_d)<2.26:continue
                branch=pick(["Littoral shrub / 1","Screw pine / 1","Screw pine / 2","Littoral shrub / 3"])
                brush_in(N@T(*p,z-.035,U(.0,tau)),branch,U(.974,1.693),tag+"Garden")
    for item in [towelmesh,luggage,railmesh,folded,unfurled]+curtains:rm(item)
nextdoor()
def glimmers():
    for j in range(4,165,4):
        p=spine[j];d=spine[j+1]-p;n=V((-d.y,d.x)).normalized()
        q=p+n*(1.719 if (j//4)%2 else -1.719)
        glow(N,(*q,level(q)+.715),1.672,(1.,.735,.478),.104)
    for i in range(6):
        y=-7.215+i*2.679
        warmspot(guest,(-.76,y,3.257),(-.237,y,.183),29.46,(1.,.77,.617),.168,1.421)
    # Bounce beneath the barrel vault, also in daylight
    for x in [-3.6,3.6]:
        for y in [-7.617,0,7.619]:
            softbox(guest,(x,y,2.558),(x,y-.47,.09),2.93,2.067,59.63,(1.,.86,.679))
        softbox(guest,(x,-12.441,2.951),(x,-8.3,1.438),4.826,2.163,144.25,(.796,.871,.988))
    for B in [pearl,spahouse]:
        for y in [-7.,-3.,.0,3.,7.]:
            glow(B,(.0,y,2.161),99.1,(1.,.698,.426),.651)
    for x,y in [(-8.079,11.764),(-1.703,16.46),(7.241,12.64),(14.85,15.68)]:
        l=warmspot(K,(x+.216,y,1.017),(x,y,8.471),749.1,(.973,.828,.509),.994,1.31)
        l['night_only']=True
    for x,y in [(4.33,9.447),(-10.241,8.771)]:
        glow(K,(x,y,2.988),66.7,(1.,.697,.464),1.079)
    # Bridge lights along the southern horizon from the main pool
    for j in range(6,len(W)-6,4):
        p=W[j]
        glow(N,(*p,Z+.273),18.22,(1.,.798,.397),.216)
glimmers()
rng.setstate(outseed)
switch_lights("noon")

