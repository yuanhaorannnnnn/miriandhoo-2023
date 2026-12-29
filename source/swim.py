"""The two buoyancy vests seen in the morning, a narrow striped towel
and the backrest on which it lies. Real embroidered threads and belt ends."""
import bmesh
use('V  /  Back from the water')
def settle_sunbeds():
    # Lift the neoprene tip up the inclined tube rather than leaving
    # a slim shaft suspended above the timber. Keep linked loungers in place.
    m=O('146 / Daylight • reclining pair').data
    p=verts_of(m)
    mask=(p[:,2]<.126)&(p[:,1]<8.452)
    f=ramp(p[:,2],.15,.091)
    p[mask,2]-=f[mask]*(p[mask,2].min()+.00164)
    m.vertices.foreach_set('co',p.ravel());m.update()
    start(H)
    tip=basic('Lounger • rubber cap','242529',.56)
    for j in (-1,1):
        B=T(-3.817+.791*j,8.943,0,.014*j)
        for side in (-1,1):
            x=side*.329
            C=B@T(x,1.041,0)
            lathe((.0,.0,.0),[(.0,-.00164),(.016,-.00164),(.022,.00026),(.023,.009),(.021,.015),(.018,.021),(.0,.022)],tip,23,C)
            rod((0,.004,.016),(0,-.03,.049),.0206,tip,16,C)
    finish('146 / Feet on the deck')
def remove_old():
    o=O('146 / December • vests')
    assert len(o.data.vertices)==27917
    b=bmesh.new();b.from_mesh(o.data)
    bmesh.ops.delete(b,geom=[v for v in b.verts if 1368<=v.index<7368 or v.index>=17171],context='VERTS')
    b.to_mesh(o.data);b.free();o.data.update()
    o.name='146 / December • vests recess, parasol and folding table'
    # The window actually has two rows of dots in the photographs. They are
    # opaque decals, not fireflies in the tracing. Give them a softer ceramic.
    frost=basic('Frit • white jade','c2c5bc',.519)
    t=Net(frost);out=first(t.nodes,'OUTPUT_MATERIAL')
    wire(out,0,t.shad(bsdf(frost).outputs[0],t.new('BsdfTransparent').outputs[0],.489))
    usemat(o,'White-cast cement • trowelled',frost)
    # Folding table. Rest the four supports with their end grain on the planks.
    q=verts_of(o.data)
    mask=(q[:,0]>-1.507)&(q[:,0]<-.5)&(q[:,1]>7.34)&(q[:,1]<7.95)
    q[mask,2]-=(q[mask,2].min()+.001636)
    o.data.vertices.foreach_set('co',q.ravel());o.data.update()
def terry():
    c=basic('Towel • interlocking grey diamond','efe9e5',.746,Sheen_Weight=.21,Sheen_Roughness=.75)
    g=Net(c,-2261,796,6);p=bsdf(c)
    u,v,w=g.split(g.attr('Cabana warp','Vector'))
    fold=g.math('PINGPONG',g.mul(g.add(u,.067),4.228),.5)
    y0=g.add(v,g.mad(fold,.379,-.069))
    repeat=g.math('SINE',g.mul(y0,tau/.1721))
    near=g.math('MINIMUM',g.add(v,1.),g.sub(1.26,v))
    power=g.map(repeat,-.034,.104)
    power=g.mul(power,g.map(near,.0146,.0162))
    uv=g.xyz(u,v,.014)
    micro=g.noise(uv,712.,3.13,.628,.324)
    loop=g.noise(g.vx(uv,(424.,126.,1.)),1.7,4.156,.57,.41)
    washed=g.noise(g.vx(uv,(26.,13.,1)),1.,5.41,.627,.46)
    tone=g.mix('514d4f','8f817c',g.map(washed,.233,.717))
    body=g.mix('fffef9',tone,power)
    fibre=g.add(g.mul(micro,.581),g.mul(loop,.419))
    wire(p,0,g.mix(body,g.map(fibre,.263,.73,.598,1.198),.839,'MULTIPLY'))
    wire(p,'Normal',g.bump(fibre,.00179,.629,g.bump(washed,.00237,.622)))
    wire(p,'Roughness',g.map(loop,.126,.771,.571,.876))
    thread=basic('Terry • edge binding','e9e5dc',.64,Sheen_Weight=.16)
    taupe=basic('Terry • inner edge','655e58',.69)
    C=H@T(-3.817+.791,8.943,0,.014)
    start(C)
    # The deck chair has a 23.43 degree rake. Bend the towel along the
    # seat hinge, then curl over the foot of the mattress, clear of the ground.
    rows=[];weave=[]
    for v0 in np.linspace(-.983,1.26,281):
        row=[]
        for x0 in np.linspace(-.392,.404,138):
            t=x0/.398;v=v0+.00611*sin(11.*x0-6.1*v0)+.009*t
            x=x0+.011*sin(4.37*v-.318)+.0063*cos(5.89*v+1.1)+.00149*sin(31*v+12*x0)
            back=max(.0,-v-.275)
            lift=.398*back+.00118*float(ramp(back,.0,.133))+.0101*exp(-((v+.281)/.058)**2)
            wave=.0051*cos(7.31*v-13.5*x0+.442)+.00466*cos(31.13*x0+7.*v)
            pinch=.027*exp(-((v+.229+.119*sin(x0*7.3))/.0472)**2)
            rolled=.00973*(.531+.469*sin(19.7*v+4.189*x0))*abs(t)**4
            pleat=.0241*exp(-((x0+.145-.066*cos(v*5.83))/.037)**2-((v-.36)/.414)**2)
            pleat+=.024*exp(-((x0-.207-.091*cos(v*4.63))/.0281)**2-((v+.537)/.581)**2)
            pleat+=.007*exp(-((v-.512+.411*x0)/.032)**2)
            whisker=.00241*sin(x0*115+v*13+sin(8*v))+ .00128*cos(x0*66-v*24.1)
            wrinkle=.00297+wave*.541+pinch+pleat+rolled*.4+whisker*.79
            y=v+(.0817*back)
            loft=max(.00229,wrinkle)+.00215*float(ramp(back,.638,.684))
            z=.475+lift+loft
            # Roll both sides and the foot in one field. A corner is an
            # offset sphere, hence the turn along the radial direction.
            ax=max(0.,abs(x)-.3445);ay=max(0.,v-1.056)
            over=hypot(ax,ay)
            if over>0.:
                r=.034+loft+.00873*float(ramp(over,0.,.029))
                phi=min(pi/2,over/.0418)
                dx=r*sin(phi)
                x=copysign(abs(x)-ax+dx*ax/over,x)
                y=y-ay+dx*ay/over
                z=.441+lift+r*cos(phi)-max(.0,over-.0418*pi/2)
                # The thicker casing below the front piping pushes the
                # hanging section out from under the rolled hem.
                y+=.011*ay/over*float(ramp(over,.03,.154))
            row.append((x,y,z))
            weave.append((x0,v0,0.))
        rows.append(row)
    grid(rows,c)
    ob=finish('146 / Morning • draped terry')
    attr(ob.data,'Cabana warp',weave,'FLOAT_VECTOR')
    md=ob.modifiers.new('Woven loft','SOLIDIFY');md.thickness=.0043;md.offset=0
    md.material_offset_rim=1;ob.data.materials.append(thread)
    md=ob.modifiers.new('Seat crease','SUBSURF');md.render_levels=1;md.levels=1
    start(C)
    for side in (0,-1):
        pipe([row[side]for row in rows],.00197,thread,n=7)
        pipe(rows[side],.0026,thread,n=7)
    rr=random.Random(5326)
    for j,(x,y,z)in enumerate(rows[-1]):
        r=rr.uniform(.021,.04);f=rr.random()
        for k in (-1,1):
            pts=[V((x+.00273*sin(t*7.+f*31)+k*.00144,y+.00246*cos(f*9.+t*4.3)-.0017*t,z-t*r))for t in np.linspace(0,1,9)]
            pipe(pts,.00073,taupe if j%23 in (0,1) else thread,n=5)
    finish('146 / Looped cotton • fringe')
def jackets():
    from mathutils.bvhtree import BVHTree
    web=M('Graphite • flotation')
    blue=M('Marine blue • vest')
    accent=basic('Ocean vest • seam binding','0e3866',.603)
    blue2=basic('Ocean vest • dark panel','052964',.431)
    strap=basic('Ocean vest • clasp','0d131a',.339)
    tape=basic('Ocean vest • reflective tape','b0c9d4',.31,.251)
    shell=M('Deck shoe • rubber')
    for m in (blue,web,blue2,accent):
        g=Net(m,-1824,-1240,6);p=bsdf(m)
        u=g.tc()
        grain=g.noise(g.vx(u,(614.,219.,551.)),1.,3.457,.637,.295)
        pooling=g.noise(g.vx(u,(34.,25.,9.6)),1.,4.548,.62,.357)
        pucker=g.noise(g.vx(u,(138.,16.3,46.7)),1.,3.143,.63,.392)
        wire(p,'Roughness',g.map(pooling,.198,.741,.55,.851))
        wire(p,'Specular IOR Level',.092)
        if 'Sheen Weight' in p.inputs:wire(p,'Sheen Weight',.039)
        if m==blue:wire(p,0,g.mix('002468','064ca5',g.map(pooling,.23,.713)))
        wire(p,0,g.mix(src(p.inputs[0]),g.map(pooling,.221,.667,.629,1.016),.526,'MULTIPLY'))
        wire(p,'Normal',g.bump(grain,.000386,.544,g.bump(pucker,.00177,.552)))
    for j in range(2):
        start(H)
        C=T(-.294 if not j else -.069,7.256 if not j else 7.481,.0,-.135 if not j else -.193)@R(.292 if not j else .338)
        cn=C.inverted()
        # Sew panels from horizontal sections. A high, scalloped neck cut and
        # an under-arm notch replace the former rectangular pads.
        def panel(side,front):
            rows=[];outer=[];edge=[];top=[]
            for i,t in enumerate(np.linspace(0.,1.,75)):
                z=.009+t*.568
                arm=.051*exp(-((t-.72)/.134)**2)
                inner=.0057+.061*float(ramp(t,.768,.967))
                outerx=.187-.0186*(1.-t)**2-arm-.027*float(ramp(t,.67,1.))
                centre=(inner+outerx)*.5;w=(outerx-inner)*.5
                inset=.0031*sin(t*14.2+j+side)
                rr=.0211 if front else .0186
                hook=.036 if front else -.025
                fade=(max(.0,sin(t*pi)))**.271
                a0=.0181+.974*float(ramp(min(t,1.-t),.0,.052))**.31
                amp=.946+.054*float(ramp(min(t,1.-t),.0,.041))
                ring0=[]
                for k in range(40):
                    a=tau*k/40;c=cos(a);b=sin(a)
                    x=side*(centre+copysign(abs(c)**.463,c)*w*amp+inset)
                    y=hook+rr*copysign(abs(b)**.382,b)*a0*(.89+.182*fade)
                    y+=.00211*sin(15*x+2.11*t)+.00168*cos(43.71*x+22.7*t-.751*j)
                    y-=.0033*exp(-((t-.77-.114*x)/.078)**2)
                    pressure=sum(exp(-((z-z1-.00274*sin(x*21+2*j+i1))/.019)**6)for i1,z1 in enumerate((.105,.192,.275)))
                    y-=pressure*.0021*(1 if front else -1)
                    topz=z+t**8*(.009*cos(59*x)+.00241*sin(41*x+3*t))
                    ring0.append(C@V((x,y,topz)))
                rows.append(ring0)
            grid(rows,blue if front else blue2,True,True,side<0)
            for e,t in ((0,-1),(-1,1)):
                add(rows[e],[tuple(range(40))[::t*side]],blue)
                pipe(rows[e],.00226,accent,n=5,loop=True)
            if front:
                # Sewn reflector patch tied to the fabric surface, including
                # the four gently raised seams. Parametric, no floating decal.
                step=V((.0,.00071,.0))
                offset=C.to_3x3()@step
                panel0=[[rows[i][k]+offset for k in range(6,14)]for i in range(58,65)]
                grid(panel0,tape,False,False,side<0)
                for k in (0,-1):
                    pipe(panel0[k],.000821,accent,n=5)
                    pipe([r[k]for r in panel0],.000812,accent,n=5)
                for k in (1,2,3):
                    pipe([u+offset*.37 for u in panel0[k+1][1:-(2 if k%2 else 1)]],.00065,blue2,n=5)
            for k in (0,20):pipe([r[k]for r in rows],.00223,accent,n=5)
        for side in (-1,1):
            panel(side,False);panel(side,True)
            # Welded shoulder and the continuous back lining.
            fillet(C,(side*.109,.004,.541),(.084,.085,.049),.024,blue)
            for z in (.111,.186,.251):
                fillet(C,(side*.14,.0071,z),(.068,.065,.042),.012,web,5)
        fillet(C,(0,-.022,.235),(.256,.047,.435),.018,blue2,6)
        for i,z in enumerate((.105,.192,.275)):
            # A full loop around the vest, down to the doubled webbing behind.
            rows=[]
            for zz,off in ((-.0149,0),(.0149,0),(.0149,.0023),(-.0149,.0023),(-.0149,0)):
                rows.append([C@V((x,y+.00636,z+zz+.00274*sin(x*21+2*j+i)))for x,y,_ in perimeter(.38+off,.106+off,.039,0,11)])
            grid(rows,web,True,True)
            A=C@T(.003*j-.014*sin(i+2.1),.063,z,.0145)
            fillet(A,(0,0,0),(.054,.011,.034),.003,strap,4)
            fillet(A,(.001,.0056,0),(.031,.006,.019),.0023,shell,4)
            for k in (-1,1):fillet(A,(k*.025,.003,.0),(.0064,.011,.028),.002,web)
            for k in (-1,1):box((0.,.0091,k*.005),(.02,.0012,.0017),accent,A)
            grid([[A@V((.021+.088*t,.007+.007*sin(t*4.76),dz+.004*sin(t*5)-.016*t))for dz in (-.013,.013)]for t in np.linspace(0.,1.,12)],web)
        pipe(spline([(-.088,-.034,.529),(-.037,-.051,.584),(.011,-.048,.585),(.089,-.033,.529)],9),.00661,web,C,n=8)
        ob=finish('146 / Buoyancy vest • '+str(j+1))
        p=verts_of(ob.data)
        p[:,2]-=p[:,2].min()+.00163
        ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
    print('INFO assembled 2 vests with return webbing',flush=True)
settle_sunbeds()
remove_old()
terry()
jackets()
use('V  /  Standing and sitting')
preview('254 Two vests',H,(.676,8.546,.784),(-.16,7.314,.284),39,71,focus=1.314,fstop=11.)
preview('255 Over one shoulder',H,(-.563,9.899,1.156),(-3.033,8.721,.55),51,71,focus=2.629,fstop=9.)
preview('256 Do not disturb',H,(-5.871,10.672,1.063),(-3.816,8.641,.629),37,149,focus=3.335,fstop=10.)
preview('257 Sun in the window',H,(-.232,5.372,1.101),(-3.219,9.222,.848),43,71,focus=4.489,fstop=12.1)
