"""Food styling for the beach table, following the table-side photograph.
Positions are local to the enamel, with clearance from the rim and other dishes.
"""
def first_hot_plate():
    global crackle,coalstain,bamboo_tip,chive,grillcrumb
    crackle=mat('Grilled ends / black cardamom','1c0f08',.56,.0,'623613',(207,247,74),.00026)
    coalstain=mat('Bamboo / fire-blackened grip','1d1513',.432,0,'6f3721',(50,278,239),.00028)
    bamboo_tip=mat('Bamboo / toasted neck','582913',.458,0,'c87835',(108,174,122),.00016)
    chive=mat('Chive tips','224314',.43,0,'749945',(689,184,367),.00027)
    grillcrumb=mat('Peanut / toasted crumb','663015',.48,0,'c67d38',(465,789,342),.00023)
first_hot_plate()

def satay(A):
    """Bamboo, seared chicken, pressed rice, banana leaf, cucumber and shallots."""
    rr=random.Random(71313);rnd=rr.uniform
    marker,settle=place_on_surface()
    q=marker()
    lathe((0,0,0),[(0,.002),(.046,.002),(.050,0),(.061,0),(.065,.0009),(.076,.0045),(.083,.007),(.097,.017),(.111,.028),(.113,.031),(.109,.032),(.094,.023),(.083,.0115),(.079,.009),(.051,.009),(0,.009)],mustardplate,144,A)
    lathe((0,0,0),[(.11,.026),(.114,.032),(.11,.033),(.106,.03)],enamelrim,144,A)
    settle(q,move=False)
    tray=A@T(0,0,0,.424)
    q=marker()
    def leaf_point(u,v):
        r=hypot(u,v)
        z=np.interp(r,[.0,.051,.079,.083,.094,.109],[.009,.009,.009,.0115,.023,.032])
        return tray@V((u,v,z+.00054+.00018*sin(713*u-2*v)+.000079*cos(1271*u+23*v)))
    rows=[]
    for u in np.linspace(-.077,.078,121):
        rows.append([leaf_point(u+.00085*sin(17*v+u*11),.0002+.032*v+.00045*sin(435*u)) for v in np.linspace(-1,1,22)])
    grid(rows,bok,True,False,True)
    for u in np.linspace(-.071,.072,34):
        pipe([leaf_point(u+v*.125,v)+V((0,0,.000068)) for v in np.linspace(-.031,.031,17)],.000168,chive,n=5)
    settle(q,False)
    # Keep the side bowl out of the skewers' projected footprint.
    C=tray@T(.013,-.066,.0,.413)@R(-.012)
    q=marker()
    vessel(C,.0295,.023,porcelain,curry,.0159)
    for k in range(111):
        a=rnd(0,tau);u=rnd(.0,.0228);r=rnd(.00017,.00131)
        oval(C@T(u*cos(a),u*sin(a),.01597,a*.3),(0,0,0),(r*.91,r*1.23,r*.65),
             rr.choice([grillcrumb,grillcrumb,grill,crackle,paste,grillcrumb]),7)
    settle(q,True,False,.000029)
    def skewer_piece(B,j):
        # Four different skewers, each with a hand-charred flat handle.
        rod((-.093,0,0),(.081,0,0),.00151,skewer,12,B)
        rod((-.105,0,0),(-.081,0,0),.00162,bamboo_tip,12,B)
        tip=[]
        for x,y,z in [(-.14,.0026,.00087),(-.139,.0039,.00121),(-.103,.0036,.00123),(-.096,.0027,.00127),(-.09,.00152,.00147)]:
            tip.append([B@V((x,y*f,z*g))for f,g in [(-1.,-.75),(-.9,-1.),(.9,-1.),(1.,-.75),(1.,.75),(.9,1.),(-.9,1.),(-1.,.75)]])
        grid(tip,coalstain,True,True,True)
        add(tip[0],[tuple(reversed(range(8)))],coalstain)
        for y in [-.0022,.0026]:
            pipe([B@V((x,y*(.78+.1*sin(130*x)),.00116+.00008*cos(331*x+j)))for x in np.linspace(-.137,-.099,18)],.000128,bamboo_tip,n=6)
        # Pinched and pressed fillet. Distinct lobes and dry hairline cracks lie on the surface.
        shift=rnd(-.2,.31)
        breaks=sorted([.19+rnd(-.036,.07),.474+rnd(-.05,.032),.748+rnd(-.03,.056)])
        phase=rnd(.0,tau)
        rows=[]
        ntu=107;nv=34
        for k,t in enumerate(np.linspace(0.,1.,ntu)):
            x=-.078+.151*t
            limb=(max(0.,sin(pi*t)))**.212
            row=[]
            for i in range(nv):
                a=tau*i/nv
                xk=x+.00021*sin(3*a+1.27*k+phase)+.00151*sin(2*a+19*t+j)
                muscle=(1+.089*sin(21*t+a+phase)+.057*sin(34*t+2*a+j)+.032*cos(48*t+3*a+j))
                tuck=sum(exp(-((t-z+.021*sin(a+9*t+phase))/.022)**2) for z in breaks)
                r=.01126*limb*muscle*(1-.387*tuck)
                r*=1+.077*cos(3*a+5.2*t+j)+.063*sin(12*a+19*t+phase)+.033*sin(24*a-56*t)
                dy=.0011*cos(phase+9*t)+.0014*sin(18*t+j)
                dz=.00117*sin(phase+17*t)
                if k in (ntu-1,0):r=.00166
                zz=dz+r*sin(a)*(.887+.141*sin(11*t+phase))+.00038*sin(22*a+39*t)
                yy=dy+r*cos(a)*(.867+.085*cos(8*t))+.00032*sin(52*t+7*a)
                row.append(B@V((xk,yy,zz)))
            rows.append(row)
        grid(rows,poultry,True,True,True)
        for row,sg in [(rows[0],-1),(rows[-1],1)]:add(row,[tuple(range(nv))[::sg]],poultry)
        for k in range(4,ntu-4):
            for h in range(2):
                p=rows[k][rr.randint(0,nv-1)]
                v=rnd(.00015,.00069);co=rr.choice([grill,poultry,poultry,grillcrumb,crackle])
                oval(I,p,(v,.76*v,rnd(.00011,.00052)),co,6)
    # Lift two of the skewers onto the first layer rather than cut across it.
    for j,(x,y,theta,tilt) in enumerate([(.002,-.017,-.049,.082),(.003,.005,.013,.064),(.006,.026,.066,.083),(-.007,.0002,-.066,.026)]):
        mark=marker()
        skewer_piece(tray@T(x,y,0,theta)@R(tilt,'Y'),j)
        settle(mark,gap=.00009)
    for j,(x,y,yaw) in enumerate([(-.051,.058,-.19),(-.029,.068,.17),(-.004,.061,-.39)]):
        q=marker()
        C=tray@T(x,y,0,yaw)@R(-.116 if j==0 else .12)
        fillet(C,(.0,.0,.0),(.0214,.0205,.021),.0059,steamrice,8)
        for k in range(114):
            a=rnd(0,tau)
            if k<=61:
                u,v,z=rnd(-.009,.009),rnd(-.0083,.0083),rnd(.0099,.01096)
            else:
                u,v,z=rr.choice([-1,1])*.01013,rnd(-.0079,.0079),rnd(-.008,.0074)
                if k%2==0:u,v=v,u
            oval(C@T(u,v,z,a)@R(rnd(-.42,.44)),(0,0,0),(.00234,.00088,.00083),ricegrain if k%5 else steamrice,7)
        settle(q)
    # Oblique cuts of cucumber, a seed channel, and onion layers.
    for j,(x,y,rot) in enumerate([(.020,.059,-.65),(.038,.058,.45),(.055,.056,-.98)]):
        q=marker();C=tray@T(x,y,0,rot)@R(.158-.12*j,'Y')@R(.131+.082*j)
        loops=[]
        for z,w in [(-.0037,.92),(-.0024,1.),(.0028,1.),(.0036,.96),(.0037,.89)]:
            loops.append([C@V((.008*w*cos(a)+.29*z,.014*w*sin(a),z))for a in np.linspace(0,tau,37,endpoint=False)])
        grid(loops,cucumbergreen,True,True)
        for k,rev in [(0,-1),(-1,1)]:
            add(loops[k],[tuple(range(37))[::rev]],cutcucumber)
        for u in [-.0021,.0021]:
            for y0 in (-.006,-.002,.002,.006):oval(C,(u+.001,y0,.0037),(.00081,.0019,.000225),honeydew,8)
        settle(q)
    for i in range(3):
        q=marker();C=tray@T((.018,-.053,.003)[i],(.08,.041,.046)[i],0,.68+i*.91)@R(.35)
        for j in range(3):
            row=[]
            for r,z in [(.008,.0),(.009,.0011),(.010,.0055),(.01,.008)]:
                row.append([C@V(((r+.00124*j)*cos(a),(r+.00124*j)*sin(a),z))for a in np.linspace(-1.26,.96,18)])
            grid(row,shallot)
        settle(q)
