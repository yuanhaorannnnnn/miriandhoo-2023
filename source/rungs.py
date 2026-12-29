"""Continuous bends down to the ocean, with two socketed returns into the
outer joist. Made in the same room axes as the fixed deck and the water line."""
import bmesh
use('V  /  Salt air')
def exits():
    wall=O('146 / Swim ladder')
    parts=[o for o in D.objects if o.type=='MESH' and o.data==wall.data]
    assert len(parts)==29
    me=wall.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<0.],context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    for o in parts:o.name=o.name.split(' / ')[0]+' / Exterior shower and privacy wall'
    m=basic('Sea ladder • 316 with a tide mark','a5a7a8',.147,.968)
    g=Net(m,-1899,531,6);p=bsdf(m)
    co=g.tc();x,y,z=g.split(co)
    pits=g.noise(co,214.6,4.531,.61,.455)
    mark=g.noise(g.vx(co,(4,7,14)),1.,5.917,.59,.269)
    low=g.map(g.mad(mark,.12,z),-1.49,-2.128)
    rust=g.mul(g.map(pits,.516,.714),g.map(mark,.361,.873))
    col=g.ramp(pits,[(.162,'98989c'),(.52,'bdbeba'),(.76,'dad8d4')])
    col=g.mix(col,'815233',g.mul(rust,.271))
    wire(p,0,g.mix(col,'584a38',g.mul(low,.796)))
    wire(p,'Roughness',g.add(g.mad(pits,.212,.064),g.mul(low,.441)))
    wire(p,'Metallic',g.mad(low,-.657,.987))
    wire(p,'Normal',g.bump(pits,.000031,.342,g.bump(mark,.00097,g.mul(low,.36))))
    mill=basic('Steps • brushed tread','8e918c',.313,.879)
    rubber=basic('Batten • wet rubber','20221f',.451,Coat_Weight=.15)
    start(I)
    T0=11.229
    slope=.242
    def at(z):return 12.366-slope*(z-.132)
    for x in (-7.545,-6.96):
        path=[(x,T0,.011),(x,T0,.486),(x,T0,.582)]
        for j in range(23):
            a=j*pi/44
            path.append((x,T0+.173*(1-cos(a)),.673+.173*sin(a)))
        line=spline([(x,T0+.173,.846),(x,11.67,.842),(x,11.852,.817),(x,12.008,.75),
                     (x,12.151,.631),(x,12.254,.478),(x,12.318,.316),(x,12.366,.132),
                     (x,at(-.124),-.124),(x,at(-.386),-.386)],6)
        path.extend(line[1:])
        path.extend([(x,at(z),z) for z in (-1.17,-2.05,-2.321,-3.452)])
        pipe(path,.0227,m,n=25)
        # Anchor plate and four countersunk bolts finish flush with the actual board.
        base=T(x,T0,-.00167)
        lathe((0,0,0),[(0,0),(.061,0),(.062,.004),(.059,.009),(.058,.011),(.031,.012),(.03,.017),(.029,.045),(.027,.047),(.022,.047),(.022,.007)],mill,44,base)
        for k in range(4):
            C=base@T(a=k*pi/2+pi/4)@T(.046,0,.011)
            cyl((0,0,.001),.0064,.004,m,14,C)
            cyl((0,0,.004),.00494,.004,mill,6,C)
            cyl((0,0,.0061),.00213,.00024,rubber,6,C)
        # Bracket axis into the vertical joist and a tapered collar at the swage.
        z=-.251
        A=T(x,12.105,z)@R(-pi/2)
        lathe((0,0,0),[(0,.0),(.063,.0),(.064,.026),(.06,.033),(.034,.035),(.028,.039),(.019,.067),(.019,at(z)-12.106)],m,25,A)
        B=T(x,at(z),z)@R(atan(slope))
        lathe((0,0,0),[(.0225,-.041),(.027,-.041),(.029,-.037),(.029,.037),(.027,.041),(.0225,.041)],mill,28,B)
        for sign in (-1,1):
            rod((x+sign*.043,12.136,z),(x+sign*.043,12.149,z),.007,m,6)
    for j in range(13):
        z=-.143-j*.27
        C=T(-7.2525,at(z),z)
        fillet(C,(0,0,0),(.583,.126,.024),.0046,mill,3)
        for k in range(5):
            fillet(C,(0,(k-2)*.021,.0128),(.527,.015,.0047),.00142,rubber,3)
        for side in (-1,1):
            fillet(C,(side*.288,.0,-.004),(.058,.127,.04),.0064,mill,3)
            cyl((0,0,0),.009,.011,m,6,C@T(.318*side,.0,-.006)@R(pi/2,'Y'))
    # A holder behind the hand piece, in view from the glass door.
    rod((7.869,8.786,1.379),(7.697,8.786,1.379),.014,m,15)
    rod((7.867,8.786,1.379),(7.848,8.786,1.379),.034,mill,23)
    cyl((7.697,8.786,1.379),.028,.061,mill,22)
    rod((7.694,8.803,1.552),(7.66,8.8,1.557),.044,m,23)
    rod((7.658,8.8,1.557),(7.654,8.8,1.557),.04,rubber,23)
    for r,n in ((.015,8),(.031,16)):
        for j in range(n):
            v=V((7.654,8.8+r*cos(j*tau/n),1.557+r*sin(j*tau/n)))
            rod(v,v+V((-.002,0,0)),.0014,mill,7)
    hardware=finish('146 / Ladder to the ocean')
    hardware.matrix_world=H
    for other in parts:
        if other==wall:continue
        clone=obj(other.name.split(' / ')[0]+' / Ladder to the ocean',hardware.data)
        clone.matrix_world=other.matrix_world.copy()
    print('INFO ladder and spray uprights',hardware.data.users,flush=True)
exits()
