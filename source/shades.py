"""A small echo of the black sunglasses visible at breakfast, here put away
at the bedside. The placement is staged. The owner's image is never used."""
use('V  /  Until we go outside')
def eyewear():
    plastic=basic('Acetate • ebony','121418',.201,Coat_Weight=.67,Coat_Roughness=.127)
    back=basic('Acetate • warm core','281b13',.211,Coat_Weight=.51,Coat_Roughness=.143)
    gold=M('Champagne • polished')
    metal=M('Brushed stainless')
    glass=basic('Sunglasses • grey green','222c2d',.084,Transmission_Weight=.374,Coat_Weight=.747,Coat_Roughness=.064,IOR=1.555)
    g=Net(glass,-1350,311,6)
    p=bsdf(glass);uv=g.tc()
    h=g.noise(g.vx(uv,(165.31,52.,26.)),2.,5.13,.574,.382)
    wire(p,'Roughness',g.map(h,.341,.78,.014,.09))
    wire(p,'Coat Roughness',g.map(h,.43,.716,.014,.076))
    wire(p,'Normal',g.bump(h,.000009,.183))
    wire(p,0,g.mix('23272c','67736c',g.map(g.split(uv)[1],-.016,.019)))
    start(H@T(3.079,3.251,.6095,.228))
    # Eye wire, pin hinge, bevelled face and two wrapped, convex lenses.
    for sign in (-1,1):
        def form(u,v,dz):
            cx=.0352;dx=.0274
            h=.0215
            x=cx+u*dx+.00213*(-v)
            y=v*h-.00321*(max(0,u+.191)**2)
            return V((sign*x,y,.01713+.00439*(1-u*u-v*v*.67)+.111*y+dz))
        def contour(t,k,dz):
            a,b=cos(t),sin(t)
            return form(k*copysign(abs(a)**.793,a),k*copysign(abs(b)**.841,b),dz)
        ts=np.arange(108)*tau/108.
        front=[]
        for r,z in [(.994,-.00291),(1.084,-.00299),(1.116,-.00266),(1.123,-.00199),(1.123,.00111),
                    (1.114,.00246),(1.098,.00288),(1.045,.00293),(1.006,.00211),(.993,.00117),(.986,-.00154),(.994,-.00291)]:
            front.append([contour(t,r,z)for t in ts])
        grid(front,plastic,True,True,sign<0)
        grid([[contour(t,r,z)for t in ts]for r,z in [(.001,-.00195),(.2,-.00195),(.4,-.00191),(.65,-.0019),(.84,-.00189),(.973,-.00188),(.996,-.0014),(.996,.00038),(.959,.00056),(.814,.00059),(.691,.00056),(.516,.00056),(.365,.00056),(.226,.00056),(.125,.00056),(.001,.00056)]],glass,True,True,sign<0)
        # Temple grips rest in different planes after folding.
        def temple(x0,y0,z0):return V((sign*x0,y0,z0))
        h0=.01147 if sign==1 else .00595
        path=[temple(*q)for q in [(.062,-.012,.014),(.0691,-.01221,.01346),(.0701,-.0128,h0+.00118),(.0611,-.0132,h0),
             (.031,-.009,h0),(-.012,-.00721,h0+.00061),(-.036,-.00613,h0+.00038),(-.051,.004318,h0),(-.063,.0104,h0-.00181)]]
        spline0=spline(path,11)
        rows=[]
        for j,o in enumerate(spline0):
            t=j/(len(spline0)-1)
            w=.0027+.0025*exp(-((t-.222)/.184)**2)+.0023*exp(-((t-.933)/.076)**2)
            rows.append([o+V((0.,w*cos(a),.00184*sin(a)))for a in np.arange(18)*tau/18])
        grid(rows,plastic if sign==1 else back,True,True,sign==1)
        add(rows[-1],[tuple(range(18))[::-sign]],plastic)
        # Hinge knuckles, minute inlaid diamonds and rivets.
        fillet(I,(sign*.065,-.0122,.01267),(.0098,.00937,.00676),.0011,plastic)
        for j in (-1,1):
            cyl((.0662*sign,-.012+.00193*j,.01627),.000818,.00051,gold,13)
        cyl((.0685*sign,-.01165,.0113),.00186,.00643,gold,24)
        cyl((.0685*sign,-.01165,.01461),.00134,.000396,metal,18)
    pipe(spline([(-.01187,-.011,.01644),(-.00611,-.011,.01729),(0.,-.013,.01819),(.00611,-.011,.01729),(.01187,-.011,.01644)],9),.002731,plastic,n=16)
    pipe(spline([(-.0097,-.0066,.01617),(-.0056,-.0077,.01646),(0.,-.0096,.01751),(.0056,-.0077,.01646),(.0097,-.0066,.01617)],7),.001054,back,n=12)
    # Place both ends relative to the actual top. Maintain the inclination
    # of the main rim and the closed temples while bringing it to rest.
    ob=finish('146 / Dark glasses • folded')
    p=verts_of(ob.data)
    from mathutils import Matrix
    # Solve the underside's tangent plane in alternating directions.
    for axis,j in [('X',1),('Y',0),('X',1),('Y',0)]:
        val=-100.;best=None
        # At equilibrium, lifting either side cannot lower the centre of mass.
        for angle in np.linspace(-.21,.21,421):
            basis=R(float(angle),axis)
            z=p@np.array(basis,'f')[2,:3]
            delta=z.min()-z.mean()
            if delta>val:val=delta;best=angle
        p=p@np.array(R(float(best),axis),'f')[:3,:3].T
    p[:,2]+=.000032-p[:,2].min()
    ob.data.vertices.foreach_set('co',p.copy(order='C').ravel());ob.data.update()
    ob['Placement']='Staged at the bedside. A visual echo of the pool photograph.'
eyewear()
use('V  /  Standing and sitting')
preview('247 Acetate',H,(3.372,3.62,.893),(3.078,3.231,.624),69,142,focus=.537,fstop=9.4)
preview('248 Two lenses',H,(3.493,3.327,.811),(3.086,3.253,.635),67,149,focus=.449,fstop=9.3)
preview('249 By the bed',H,(3.843,4.484,1.029),(2.651,3.333,.799),48,142,focus=1.547,fstop=7.35)
preview('250 Wake',H,(3.611,3.969,.821),(2.431,3.555,.73),54,149,focus=.904,fstop=4.9)
preview('251 Where the window falls',H,(3.112,2.987,.739),(3.083,3.257,.6294),49,142,focus=.291,fstop=12.5)
preview('252 On the bedside',H,(3.193,2.977,.781),(3.076,3.266,.632),54,149,focus=.339,fstop=9.4)
preview('253 Later in the room',H,(3.137,3.041,.728),(3.06,3.246,.631),66,74,focus=.245,fstop=10.)
