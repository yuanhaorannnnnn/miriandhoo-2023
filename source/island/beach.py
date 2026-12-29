"""Exteriors only. The beach-house roof and pool courtyard use separate local bays."""
beach_rng=rng.getstate()
rng.seed(89283)
assert len(beachanchors)==41
remove('10')
cabanas=[o.matrix_world.copy() for o in oldgroup('15').objects if o.name.startswith("Sand • pair")]
remove('15',('Sand • pair',))
group("Island  /  Beach suites")
aloe=spun('Outdoor canvas • lime','777331','bec45a',174)
seabreeze=glassmat('Sea glass • privacy','f6fffd',.044,1.632,(.63,.764,.762))
shutter=mat('Wooden slats • oiled','2b1b17',.401,0,'654121',(17,14,3),.0013)
woodwrap=measured('Soffit • honeyed wood','plywood',(.504,.04,.697),(.0,.562,.0),'70432c','a36742',.481,.0008)
fibre=[mat("Ulin • tile "+str(i),a,.688,0,b,(16,14,8),.0061) for i,(a,b) in enumerate([('30201a','66432c'),('311f1d','5f4435'),('32201d','5b392e'),('3b201c','714637')])]
def beachroof():
    start()
    def C(theta,y,h=0):
        return ((4.134+h)*sin(theta),y,2.314+(3.601+h)*cos(theta))
    def arch(y,r):
        rows=[[C(a,y+t,k) for t,k in [(-r,-.065),(-r,-.216),(r,-.216),(r,-.065)]] for a in np.linspace(-2.064,2.064,65)]
        grid(rows,carbon,True,True)
    for y in np.linspace(-7.07,5.463,8):
        arch(y,.074)
    for y in (-7.102,5.498):
        grid([[C(a,y,h) for h in (-.185,.082)] for a in np.linspace(-1.458,1.458,63)],carbon)
        for a in [-1.478,1.478]:beam(C(a,-7.115,-.134),C(a,5.506,-.134),.199,.151,carbon)
    for y in np.arange(-7.082,5.46,.109):
        grid([[C(a,y+t,-.074) for t in (0,.106)] for a in np.linspace(-1.449,1.449,33)],woodwrap)
    grid([[C(a,y,-.069) for y in [-7.119,5.493]] for a in np.linspace(-1.47,1.47,53)],umber)
    for sign in (-1,1):
        for a in np.arange(1.45,2.032,.096):beam(C(sign*a,-6.905,-.167),C(sign*a,5.425,-.167),.081,.076,walnut)
        # cedar tiles overlap one course
        for j in range(29):
            a=sign*j*.05;b=sign*(j+1)*.05
            for i in range(49):
                y0=max(-7.143,-7.143+i*.264-(j%2)*.124)
                y1=min(5.534,-7.143+(i+1)*.264-(j%2)*.124)
                if y0>=y1:continue
                dh=U(.031,.039)
                grid([[C(angle,y,k) for y in (y0,y1-.001)] for angle,k in [(a,.007),(b,dh),(b,-.001)]],pick(fibre),False,False,sign<0)
    finish('Beach / Arched shingle canopy')
def beachcourt():
    start()
    # white drum • glass sliders with linen screens behind the reflection
    box((0,-1.872,.101),(6.127,10.021,.321),slab)
    box((0,-1.907,2.243),(5.722,9.161,4.121),plaster)
    box((0,2.702,1.779),(5.181,.092,2.991),carbon)
    box((0,2.757,1.786),(4.982,.061,2.739),umber)
    for i in range(4):
        x=1.246*(i-1.5)
        for j in range(17):
            xx=x+(j-8)*.072
            box((xx,2.789,1.795),(.066,.033,2.699),shutter if abs(x)<1.49 else drape2)
        grid([[(x+k,2.841,z) for k in [-.606,.606]] for z in (.445,3.112)],seabreeze)
        box((x-.617,2.84,1.79),(.061,.069,2.78),carbon)
        box((x-.555,2.878,1.483),(.012,.016,.241),zinc)
    for sign in (-1,1):
        for j in range(12):
            cyl((sign*(2.479-j*.076),2.797,1.739),.038,2.788,linen,8)
        for x in [1.242,2.492]:
            box((sign*x,2.872,1.764),(.067,.088,2.816),carbon)
        for t in [.433,3.124]:
            box((0,2.864,t),(5.124,.159,.078),carbon)
    for i in (-1,1):
        box((i*2.576,-2.612,2.622),(.671,1.891,2.548),plaster)
        box((i*2.882,-2.656,2.564),(.063,1.607,2.434),seabreeze)
        for y in [-6.398,-4.411,1.236]:
            box((i*2.907,y,2.217),(.111,.134,4.136),shutter)
        box((i*3.449,-.124,.209),(.414,14.092,.197),coralstone)
        box((i*3.661,-.122,.274),(.064,14.063,.204),plaster)
    box((0,2.914,.272),(5.177,.11,.099),ebony)
    box((0,-6.493,1.699),(3.926,.122,3.031),oak)
    for x in np.arange(-1.902,1.916,.094):box((x,-6.568,1.684),(.073,.087,2.984),woodwrap)
    box((.157,-6.609,1.526),(1.542,.189,2.774),carbon)
    box((.171,-6.697,1.49),(1.382,.045,2.665),walnut)
    for x in np.arange(-.485,.842,.122):box((x,-6.724,1.481),(.003,.004,2.651),umber)
    for z in [.865,1.385]:rod((.665,-6.719,z),(.665,-6.792,z),.011,steel)
    rod((.665,-6.797,.845),(.665,-6.797,1.412),.019,steel)
    box((0,-6.694,.096),(2.249,.922,.25),slab)
    box((0,-7.206,.042),(2.219,.424,.116),slab)
    for x in (-1.316,1.421):
        box((x,-6.671,1.884),(.161,.151,.497),carbon)
        box((x,-6.752,1.889),(.095,.014,.392),powder)
    finish("Beach / Street entrance and drawn windows",.004)
    start()
    for j in [1,-1]:
        sunbed(T(1.654+.677*j,4.463,.374,-.104),False)
    # A low openwork bronze basket table, clear of both seat pads.
    B=T(1.712,5.038,.376)
    for a in np.arange(30)*tau/30:
        pipe([(.173*cos(a),.173*sin(a),.0),(.147*cos(a+.27),.147*sin(a+.27),.186),(.221*cos(a+.46),.221*sin(a+.46),.392)],.0064,carbon,B,6)
    for z,r in ((.011,.178),(.379,.222)):
        pipe([(r*cos(t),r*sin(t),z) for t in np.linspace(.0,tau,51)],.0114,ebony,B,8,True)
    cyl((.0,.0,.399),.232,.023,walnut,48,B)
    finish("Beach / Pair on the deck")
beachroof()
beachcourt()
beachprotos=list(coll.objects)
part('courts')
def within(row):
    mask=[]
    for k,m in enumerate(beachanchors):
        v=m.inverted()@row
        if abs(v.x)<courts[k][4]+.046 and -7.556<v.y<9.822:mask.append((k,v))
    return mask
def green_buffer():
    for c in [oldgroup("14"),oldgroup("15"),next(k for k in bpy.data.collections if k.name.startswith("Island  /  Palms"))]:
        for o in list(c.objects):
            if o.type!="MESH":continue
            v=o.matrix_world.translation
            if within(v):
                rm(o)
    for i,B in enumerate(beachanchors):
        install_court(i,B)
        hw=courts[i][4]
        # At least a pair of tall plants just inside the garden wall. No repeated interior.
        for k in [-1,1]:
            for j in range(5):
                p=N.inverted()@B@V((k*(hw-U(.873,1.092)),U(-4.1,2.31),0))
                q=pick([v for v in bpy.data.meshes if v.name.startswith("Screw pine")])
                o=obj("Beach / Understory",q)
                o.matrix_world=N@T(p.x,p.y,level(p)+.292,U(0,tau))@Matrix.Scale(U(.773,1.216),4)
        for j in range(6):
            p=N.inverted()@B@V((-hw+.041,4.199+.886*j,0))
            q=pick([v for v in bpy.data.meshes if v.name.startswith("Littoral shrub")])
            o=obj("Beach / Ti garden",q)
            o.matrix_world=N@T(p.x,p.y,level(p)-.042,U(0,tau))@Matrix.Scale(U(.923,1.366),4)
    for proto in beachprotos+list(basin_templates.values()):rm(proto)
green_buffer()
def beachsets():
    start()
    awning(I,1.638)
    for k in [-1,1]:sunbed(T(k*.647,1.048,0,-.083*k),False)
    o=finish("Two in shade")
    for idx,X in enumerate(cabanas):
        p=N.inverted()@X@V((0,0,0))
        d=V((N.inverted()@X).to_3x3()@V((0,1,0)))
        for i in range(22):
            if within(N@p) or level(p)<1.238:p+=d*.252
            else:break
        w=N@V((p.x,p.y,level(p)-.052))
        A=X.copy();A.translation=w
        relative_copy(o,A,coll,"Coral sand / Umbrella & lounges")
    rm(o)
beachsets()
still("57 Pool court",beachanchors[28],(.139,13.666,1.882),(.026,1.141,1.913),24.01,(0,.056))
still("58 To the beach",beachanchors[12],(-.686,5.783,1.773),(.524,11.623,1.598),31,(0,-.071))
still("59 Arrive",beachanchors[31],(.116,-12.184,1.684),(.026,-6.49,1.622),20,(0,.016))
rng.setstate(beach_rng)

