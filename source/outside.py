"""An unoccupied breakfast corner on the outer deck. A dark glass inset in
a turned frame, woven resin chairs and the ring near the exterior shower are
inferred from a contemporary guest view of another overwater suite."""
use('V  /  Salt air')
def resin():
    m=basic('Resin cane • dark coffee','49372b',.427)
    g=Net(m,-1842,662,6);p=bsdf(m)
    co=g.tc()
    q=g.noise(co,23.,3.731,.59,.312)
    r=g.noise(co,492.7,4.4,.641,.331)
    pigment=g.ramp(g.add(g.mul(q,.693),g.mul(r,.32)),[(.219,'231e19'),(.58,'44362c'),(.842,'826557')])
    wire(p,0,pigment);wire(p,'Normal',g.bump(r,.000249,.53))
    wire(p,'Roughness',g.map(q,.122,.741,.431,.268))
    wire(p,'Coat Weight',.317)
    return m
def patio_table():
    timber=board_colour('Skirt • dark honey',('291d16','59381f','79522f','987454'),'896e51')
    zip=resin()
    frame=basic('Terrace • cast bronze','3c342c',.398,.537)
    rubber=basic('Adjustable rubber glide','191b1d',.535)
    glass=basic('Smoked glass • 10 mm','765740',.048,Transmission_Weight=.963,IOR=1.504)
    spec=bsdf(glass);wire(spec,'Coat Weight',.341)
    fabric=basic('Outdoor cushion • sky grey','a3a399',.71)
    g=Net(fabric,-1792,488,5)
    tex=g.noise(g.tc(),479.8,3.1,.536,.381)
    p=bsdf(fabric);wire(p,'Sheen Weight',.327)
    wire(p,0,g.mix('86877f','d0cfc1',tex));wire(p,'Normal',g.bump(tex,.000236,.536))
    start(H)
    centre=T(-6.387,8.586,-.0017,.0983)
    lathe((0,0,.724),[(.463,-.05),(.516,-.05),(.525,-.046),(.526,-.003),(.523,.001),(.497,.004),(.488,.002),(.487,-.009),(.461,-.013),(.46,-.043),(.463,-.05)],timber,119,centre)
    lathe((0,0,.724),[(0,-.009),(.483,-.009),(.486,-.006),(.486,-.001),(.484,.001),(0,.001)],glass,109,centre)
    lathe((0,0,.724),[(.439,-.089),(.507,-.089),(.507,-.052),(.439,-.05),(.439,-.089)],zip,84,centre)
    for k in range(4):
        C=centre@T(.0,.0,.0,pi/4+k*pi/2)
        box((.371,0,.327),(.046,.057,.636),timber,C)
        cyl((.371,0,.005),.02,.01,rubber,16,C)
        box((.227,0,.625),(.454,.041,.061),frame,C)
        rod((.371,0,.348),(.271,.0,.612),.009,frame,9,C)
    for j in range(192):
        B=centre@T(a=tau*j/192)
        box((.507,.0,.654),(.0041,.0146,.037),zip,B)
    table=finish('146 / Dark glass by the window',.00093)
    orient_boards(table.data)
    def woven_chair(label,B):
        start(H@B)
        # Centre of seat. The back is the local -Y side.
        for hand in [-1,1]:
            for side in [-1,1]:
                top=.716 if side<0 else .419
                rod((hand*.219,side*.224,.009),(hand*.205,side*.187,top),.0131,frame,12,r2=.0184)
                cyl((hand*.219,side*.224,.006),.013,.012,rubber,12)
            pipe(spline([(hand*.204,.186,.379),(hand*.218,.143,.61),(hand*.22,.082,.642),(hand*.22,-.139,.645),(hand*.206,-.197,.697)],6),.014,zip,n=10)
            rod((hand*.215,-.203,.124),(hand*.215,.201,.124),.009,frame)
            rod((hand*.204,-.199,.344),(hand*.204,.19,.344),.0141,frame)
        fillet(I,(0,-.001,.392),(.418,.403,.074),.026,fabric,6)
        ring((0,0,.415),.403,.393,.018,0.,.0018,fabric)
        for side in (-1,1):
            rod((-.208,side*.179,.358),(.208,side*.179,.358),.014,zip,10)
        # A separate round-over at the top. The horizontal weft passes
        # alternately in front of and behind every second upright strand.
        def back(u,t,offset=.0):
            return V((.212*u,-.184-.049*(1-u*u)-.042*t+offset,.382+.402*t+.021*t*(1-u*u)))
        for sign in (-1.,1.):
            pipe([back(sign,a/19)for a in range(20)],.016,zip,n=10)
        for t in (0.,1.):
            pipe([back(k/28-1,t)for k in range(57)],.016,zip,n=10)
        for i in range(39):
            u=i/19.-1
            pipe([back(u,k/18)for k in range(19)],.00361,zip,n=6)
        for j in range(37):
            rows=[]
            for dv in (-.0104,.0104):
                rows.append([back(k/38.-1,j/36+dv,.00496*cos(pi*(k*.5+j)))for k in range(77)])
            grid(rows,zip,True)
        return finish('146 / Woven seat '+str(label))
    for j,(ang,radius,turn)in enumerate([(-.99,.844,.067),(.781,.857,-.13),(2.714,.78,.028)]):
        # Face towards the centre of the table.
        woven_chair(j+1,centre@T(radius*cos(ang),radius*sin(ang),0,ang+pi/2+turn))
def in_reach():
    start(H)
    rope=basic('Throwline • braided nylon','d4c9aa',.597)
    buoy=basic('Flotation • orange','e65016',.449,Coat_Weight=.23)
    silver=basic('Retroreflective strips','e9e6d8',.328,Metallic=.291)
    wall=M('Brushed stainless')
    B=T(7.757,7.913,1.546,.0)@R(-pi/2,'Y')
    for i in range(8):
        b=i*pi/4-.101
        e=b+(.202 if not i%2 else pi/2-.202)
        b=pi*(i//2)/2+(.101 if i%2 else -.101)
        e=b+(.202 if not i%2 else pi/2-.202)
        r=.056 if i%2 else .0571
        rows=[]
        for a in np.linspace(b,e,34 if i%2 else 8):
            rows.append([B@V(((.28+r*cos(t))*cos(a),(.28+r*cos(t))*sin(a),r*sin(t)))for t in np.arange(20)*tau/20])
        grid(rows,buoy if i%2 else silver,True,True,True)
    line=[]
    for i in range(4):
        for j in range(27):
            a=i*pi/2+j*pi/54
            r=.342+.02*sin(a*2)**2
            line.append(B@V((r*cos(a)-.018*abs(sin(a*2)),r*sin(a),.003*sin(8*a))))
    pipe(line,.0061,rope,n=9,loop=True)
    for i in (-1,1):
        box((7.842,7.913+.147*i,1.777),(.056,.042,.155),wall)
        pipe([(7.844,7.913+.147*i,1.758),(7.678,7.913+.147*i,1.758),(7.671,7.913+.147*i,1.824)],.0115,wall)
    for j in range(6):
        pipe([B@V((.085*cos(a)-.048-.003*j,.081*sin(a)+.004*j,.062+.009*j))for a in np.arange(39)*tau/39],.0062,rope,n=7,loop=True)
    pipe([(7.689,7.914,1.85),(7.689,7.937,1.744),(7.663,7.963,1.594),(7.656,7.945,1.551)],.0062,rope,n=7)
    finish('146 / Throwline and buoy')
patio_table();in_reach()
use('V  /  Standing and sitting')
preview('281 On the glass',H,(-5.232,9.73,1.383),(-6.447,8.681,.714),37,149,fstop=7.38)
preview('282 The other chair',H,(-6.659,7.765,1.146),(-6.141,10.151,.863),35,149,fstop=6.31)
preview('283 Down the ladder',H,(-7.281,10.346,1.371),(-7.268,12.513,.248),31,149,fstop=8.12)
preview('284 The outside shower',H,(4.536,8.268,1.478),(7.549,8.881,1.145),34,149,fstop=7.6)
preview('285 At the waterline',H,(-7.123,14.116,-1.67),(-6.427,10.091,.542),26,149,fstop=8.52)
preview('286 From one end',H,(-5.862,11.673,1.54),(3.416,9.762,.742),33,149,fstop=7.82)
