"""A cold glass at lunch, and a broken damp ring where it had been.
The outer wall, glass-to-water boundary and water-air meniscus meet edge to
edge. There is no water cylinder intersecting a complete inner air surface."""
use('V  /  The late lunch')
Dine=O('Beach table / Satay').matrix_world@T(0,0,-.004)
def thin_glass(title,tint,n,r,shadow):
    m=basic(title,tint,r,IOR=n,Transmission_Weight=1.)
    p=bsdf(m);g=Net(m,-753,670,4)
    # The interface for a ray entering a side from the liquid is water to crown glass.
    f=g.new('BsdfGlass',title)
    wire(f,0,tint);wire(f,'Roughness',r);wire(f,'IOR',n)
    tr=g.new('BsdfTransparent');wire(tr,0,shadow)
    wire(first(g.nodes,'OUTPUT_MATERIAL'),0,g.shad(f.outputs[0],tr.outputs[0],g.new('LightPath').outputs['Is Shadow Ray']))
    g.nodes.remove(p)
    return m
def cold_glass():
    global wetglass
    wetglass=thin_glass('Glass • rolled lip',(.985,.997,.999),1.494,.014,(.823,.883,.913))
    water=thin_glass('Glass • chilled infusion',(.979,1.,.952),1.333,.009,(.843,.941,.827))
    interface=thin_glass('Glass • wet inner face',(.992,.997,.986),1.494/1.333,.009,(.957,.97,.961))
    dew=thin_glass('Cool air • beads',(.955,.967,.974),1.328,.074,(.935,.947,.94))
    g=Net(wetglass,-1800,-910,5)
    surface=first(g.nodes,'BSDF_GLASS')
    h=g.noise(g.vx(g.tc(),(107.,96.,11.39)),1.,4.,.541,.175)
    wire(surface,'Normal',g.bump(h,.000029,.31))
    wire(surface,'Roughness',g.map(h,.243,.706,.008,.053))
    A=Dine@T(.166,.281,.0,.246)
    start(A)
    def revolve(section,ma,n=128):
        rows=[]
        for r,z in section:
            row=[]
            for j in range(n):
                a=j*tau/n
                # Subtle pressed flutes fade out well below the polished lip.
                d=r+(.000227*sin(18*a)+.000052*sin(36*a))*ramp(r,.028,.031)*ramp(z,.007,.016)*ramp(z,.094,.051)
                row.append((cos(a)*d,sin(a)*d,z))
            rows.append(row)
        grid(rows,ma,True,True)
    level=.0982
    revolve([(.00001,.00165),(.0171,.00131),(.0261,.0011),(.0273,.00031),(.02899,.000045),(.03042,.000045),
             (.0315,.00068),(.0321,.0018),(.0326,.00333),(.0328,.00592),(.033,.0093),(.03324,.018),(.0339,.037),
             (.0347,.0663),(.0354,.09),(.03584,.106),(.0362,.12),(.03647,.13404),(.03645,.13507),(.0362,.13571),(.03577,.13608),(.03513,.13615),(.03464,.136),(.03423,.13561),(.03404,.13449),(.03379,.118),(.03293,level)],wetglass)
    revolve([(.03293,level),(.03262,.088),(.03189,.055),(.03119,.027),(.03091,.015),(.03036,.0128),(.02929,.01191),(.027,.01141),(.019,.01132),(.00001,.01122)],interface)
    revolve([(.03293,level),(.03286,.09751),(.03264,.09707),(.03185,.09673),(.03058,.09655),(.026,.09654),(.00001,.09654)],water)
    o=finish('Hawker / A cool glass')
    o['Glass IOR']=1.494;o['Water IOR']=1.333
    rng=random.Random(6285);U=rng.uniform
    # A slice of green lime just below the meniscus.
    pith=basic('Lime • albedo','e0d992',.663,Subsurface_Weight=.16,Subsurface_Scale=.00166)
    skin=basic('Lime • zest','568016',.438)
    juice=basic('Lime • vesicles','b2c150',.261,Subsurface_Weight=.31,Subsurface_Scale=.0013)
    cells=basic('Lime • pulp','d2d970',.239,Subsurface_Weight=.27,Subsurface_Scale=.001)
    for ma in [skin,juice,cells]:
        n=Net(ma,-1318,409,5)
        pit=n.noise(n.tc(),871.,2.7,.61,.22)
        p=bsdf(ma)
        wire(p,0,n.mix(src(p.inputs[0]),n.map(pit,.23,.668,.31,1.156),1,'MULTIPLY'))
        wire(p,'Normal',n.bump(pit,.00043,.549))
    start(A)
    C=T(.0031,-.0024,.0896,.76)@R(-.126)
    lathe((0,0,0),[(.02248,-.002),(.02311,-.00196),(.02337,-.00163),(.02324,.00204),(.02287,.00218),(.02247,.00201)],skin,72,C)
    cyl((0,0,0),.0225,.00395,pith,86,C)
    for j in range(10):
        s0=tau*j/10+.031;e0=tau*(j+1)/10-.031
        rows=[]
        for k in range(4):
            rad=(.0021,.0069,.014,.02018)[k]
            rows.append([C@V((rad*cos(a),rad*sin(a),.00211+.000116*sin(41*a+1.786*k)))for a in np.linspace(s0,e0,11)])
        grid(rows,juice)
        for k in range(25):
            r=U(.005,.019);a=U(s0,e0)
            cyl((0,0,0),.000326,.00023,cells if k%3 else juice,8,C@T(r*cos(a),r*sin(a),.00224,a+pi/2),U(1.31,3.411))
    finish('Hawker / Ten segments')
    # Slight adhesion rings, coalescing droplets and the glass foot.
    start(A)
    def bead(X,r,v=1.,flatten=1.):
        count=9 if r<.00062 else 14
        rows=[]
        for t in (0.,.285,.685,1.108,1.372,1.568):
            rows.append([X@V((r*v*cos(t)*cos(a),r*cos(t)*sin(a),r*(flatten*sin(t)-.088)))for a in np.arange(count)*tau/count])
        grid(rows,dew,True,True)
    occupied=[]
    for j in range(1688):
        rad=U(.00012,.00036)+.00116*U(0.,1.)**6
        ang=U(0,tau);z=U(.009,.1043)
        if z>.092 and U(0,1)<.88:continue
        w=.033+.028*(z-.0093)+(.000227*sin(18*ang)+.000052*sin(36*ang))*ramp(z,.007,.016)*ramp(z,.094,.051)
        stretch=1.+U(0,.61)*min(1.,rad*983)
        v=(ang*.035,z)
        if any((v[0]-x0)**2+(v[1]-y0)**2<((r0+rad)*1.08)**2 for x0,y0,r0 in occupied):continue
        occupied.append((*v,rad*stretch*.933))
        # Lift over rolled glass. Embed only the crown's rim.
        X=T(0.,0.,z,ang)@T(w-.000038,0.,0.)@R(pi/2-.028,'Y')
        bead(X,rad,stretch,U(.421,.894))
    beads=finish('Hawker / Condensation • beads on the tumbler');beads.visible_shadow=False
    start(Dine)
    gloss=basic('Hawker • wiped water mark','6d5135',.126,Coat_Weight=.636,Coat_Roughness=.047,IOR=1.333)
    ringpos=T(.293,.286,.00003,.22)
    for a,b in [(.0,1.162),(1.371,1.667),(1.752,3.31),(3.995,4.162),(4.512,5.92),(6.01,6.18)]:
        strips=[]
        for t in np.linspace(a,b,39):
            z=max(0.,sin((t-a)/(b-a)*pi))**.46
            r=.0307+.000859*cos(6*t)+.000431*sin(41*t)
            q=.00154*z*(1.62+.62*cos(17*t)+.445*sin(93*t))
            strips.append([ringpos@V(((r+dx*q)*cos(t),(r+dx*q)*sin(t),height0*.00018*z))for dx,height0 in [(1,-.37),(.934,.72),(.61,1.),(-.44,.86),(-1.,-.17)]])
        grid(strips,gloss)
    for i in range(137):
        b=U(0,tau);r=.0307+U(-.011,.0148)
        spot=ringpos@T(r*cos(b),r*sin(b),0) if i<84 else T(U(.223,.269),U(.234,.312),.000016)
        bead(spot,U(.00022,.00179),U(.83,1.532),U(.206,.663))
    finish('Hawker / Halo • still wet')
def props():
    # Add a few sesame and seared flakes only on the unoccupied portion of the table.
    rng=random.Random(367);U=rng.uniform
    start(Dine)
    seed=basic('Kitchen • sesame','d2ae73',.748)
    for j in range(21):
        C=T(.323+U(-.064,.029),-.226+U(-.037,.02),.000016,U(0,pi))
        q=U(.000329,.00166)
        lathe((0.,0.,0.),[(q*.58,0),(q,.000276),(q*.713,.00065),(q*.13,.000696)],seed if j%3 else M('Peanut / toasted crumb'),9,C,1.34)
    finish('Hawker / Toasted remnants')
cold_glass()
props()
use('V  /  Standing and sitting')
preview('215 Lime',Dine,(.556,.503,.207),(.167,.27,.081),69,157,focus=.46,fstop=8.4)
preview('216 Cold water and tea',Dine,(.752,.446,.389),(.023,.082,.066),48,157,focus=.714,fstop=9.1)
preview('217 An empty chair',Dine,(.847,-.173,.457),(-.275,.183,.201),34,157,focus=.981,fstop=6.7)
preview('218 Past the frangipani',Dine,(-.676,.559,.426),(.076,.102,.079),46,157,fstop=9.2)
preview('219 By the counter',K,(-6.798,8.211,1.015),(-4.971,6.911,.955),36,157,focus=2.051,fstop=5.7)
