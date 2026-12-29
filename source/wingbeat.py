"""The small dark bird crossing the palm in the beach photograph.
Approximate Corvus proportions. Tapered outer primaries over a folding hand;
the upper arm, forearm and wrist move separately over a wingbeat.
All geometry, curves and poses are native data."""
use('V  /  Under the two palms')
def corvid():
    ink=basic('Wing • blue black primaries','18191e',.376,Sheen_Weight=.114,Sheen_Roughness=.63)
    cover=basic('Wing • scapulars','171a1b',.472,Sheen_Weight=.192)
    vane=basic('Wing • soft black','0c0e0f',.429,Sheen_Weight=.261)
    keel=basic('Wing • neck','43403b',.68,Sheen_Weight=.136)
    obsidian=basic('Wing • eye','080808',.141,Coat_Weight=.3,Coat_Roughness=.02)
    bill=basic('Wing • bill','24221f',.35)
    start()
    # Body sections from the base of the tail to the head. Dorsal plane z = 4 cm.
    contour=[(-.136,.004,.007,-.001),(-.095,.028,.027,-.006),(-.055,.039,.044,-.004),(-.011,.043,.051,.0),
             (.036,.044,.057,.004),(.067,.039,.046,.013),(.094,.034,.041,.026),(.123,.028,.031,.032)]
    def torus(C,data,m):
        rings=[]
        for x,w,h,z in data:
            rings.append([C@V((x,w*cos(a),z+h*sin(a)))for a in np.arange(24)*tau/24])
        grid(rings,m,True,True)
    torus(I,contour[:6],cover)
    torus(I,contour[5:],keel)
    oval(I,(.119,.0,.042),(.045,.033,.034),vane,26)
    torus(I,[(.136,.016,.013,.043),(.15,.014,.011,.047),(.167,.011,.01,.046),(.189,.006,.006,.042),(.204,.002,.003,.037),(.205,.0001,.001,.033)],bill)
    torus(I,[(.138,.017,.008,.034),(.157,.013,.005,.033),(.184,.008,.002,.035),(.201,.0004,.0005,.033)],vane)
    for side in (-1,1):
        oval(I,(.132,.0301*side,.049),(.0051,.00391,.00471),obsidian,16)
        oval(I,(.159,.0122*side,.051),(.005,.0016,.00134),vane,12)
        # Legs and the folded foot on either side of the tail fan.
        p=(-.034,.018*side,-.027);q=(-.047,.019*side,-.047);r=(-.102,.012*side,-.037)
        rod(p,q,.0064,vane,8);rod(q,r,.00335,bill,8,I,.00241)
        for j in range(3):
            s0=V(r)+V((-.026,.005*(j-1),.005))
            pipe([r,s0,s0+V((-.004,.0,.004))],.00108,vane,n=5)
    for i in range(-5,6):
        base=V((-.081,i*.002,.003))
        d=V((-.169+.00073*i*i,.00681*i,-.004+.00037*i*i))
        rows=[]
        for t in np.linspace(.0,1.,13):
            row=[]
            for u in (-1.,0.,1.):
                w=.00981*(.127+.901*sin(t*pi)**.431)
                row.append(base+d*t+V((.00321*abs(u),u*w,-.004*sin(pi*t)+abs(u)*.00082)))
            rows.append(row)
        grid(rows,vane if i%2 else cover)
    body_count=len(verts)
    # Use millimetre control points on a nearly level wing. All secondary
    # feathers originate on the forearm, all primaries on the hand.
    for side in (-1,1):
        def P(x,y,z):return V((x*.001,y*side*.001,z*.001))
        def feather(a,b,w,ma,cant,flex):
            tdir=b-a;plane=V((tdir.y,-tdir.x,0)).normalized()
            if plane.x<0:plane=-plane
            batch=[]
            for t in np.linspace(.0,1.,21):
                row=[]
                wing=sin(pi*t**1.318)**.38
                mid=a+tdir*t+P(flex*sin(t*pi),0,3.91*sin(pi*t)-2.4*t*t)
                for u in (-1.,-.45,0.,.287,1.):
                    r=w*.001*(.035+wing)*u*(1.147 if u<0 else .583)
                    row.append(mid+plane*r+V((.0,.0,r*cant-abs(r)*.143)))
                batch.append(row)
            grid(batch,ma,True,False,side<0)
            pipe([r[2]+V((.0,.0,.00015))for r in batch[:17]],.000483,cover,n=4)
        for j,(x,y) in enumerate([(43,302),(12,341),(-21,368),(-51,363),(-88,347),(-112,318),
                                    (-128,283),(-137,246),(-141,226),(-146,208)]):
            feather(P(67-j*6,185-j*2,31.8-j*.17),P(x,y,2.+j*.614),14.8 if j<6 else 17.51,
                    ink if j%2 else vane,.112+j*.023,9.1)
        for j in range(13):
            t=j/12
            feather(P(41-31*sin(t*pi),166-135*t,32),P(-144+48.6*t*t,197-159*t,6.7+4.*t),15.4,cover,.28,6.9)
        # Leading edge and over- / under-wing coverts.
        rows=[]
        for x,y,z,r,t in [(16,20,29,51,21),(-2,86,31,55,16),(22,139,33,56,13),(42,176,30,49,9),(40,204,26,38,6),(28,248,23,24,4),(7,273,16,6,2)]:
            rows.append([P(x+r*cos(a),y,z+t*sin(a))for a in np.linspace(0,tau,14,endpoint=False)])
        grid(rows,cover,True,True,side>0)
        for j in range(21):
            t=j/20.
            for sign in (-1,1):
                feather(P(32+38*sin(t*2.1),25+171*t,32+sign*8),
                        P(-96+73*t*t,38+223*t,16+sign*9),16.77,
                        vane if j%2 else cover,.3,4.16)
    crow=finish('Hawker / The crossing')
    crow['Source']='Small dark bird above two palms. Morphology, distance and motion inferred.'
    vo=verts_of(crow.data)
    x,y,z=vo[body_count:].T
    l=np.abs(y)
    # Blend rotations over the joints to avoid breaks at the elbow and wrist.
    def pose(phase):
        angle=pi/180
        # Upstroke folds the hand, downstroke extends and cups the air.
        flex=(1+sin(phase))*.5
        a=angle*(23+40*cos(phase)+8.*cos(2*phase+.14))
        b=angle*(11+58*cos(phase-.371)+3.7*cos(2*phase+.248))
        c=angle*(-1+65*cos(phase-.634)-12.*flex)
        d=angle*(-6+76*cos(phase-.721)-13.*flex)
        def clamp(x,v):return np.maximum(0.,np.minimum(v,x))
        s0=clamp(l-.018,.073);s1=clamp(l-.091,.093);s2=clamp(l-.184,.081);s3=np.maximum(l-.265,.0)
        zz=np.minimum(.018,l)*0+.033
        yy=np.minimum(l,.018)
        for a0,q in [(a,s0),(b,s1),(c,s2),(d,s3)]:
            yy=yy+cos(a0)*q;zz=zz+sin(a0)*q
        span=ramp(l,.019,.196)
        sweep=ramp(l,.109,.379)
        xd=-.034*span*flex-.065*flex*sweep
        camber=lerp(a,b,ramp(l,.059,.135))
        camber=lerp(camber,c,ramp(l,.145,.216))
        camber=lerp(camber,d,ramp(l,.208,.335))
        zz=zz+(z-.033)*np.cos(camber)-.089*span*x*sin(phase-.116)
        yy=yy-(z-.033)*np.sin(camber)
        v=vo.copy();v[body_count:]=np.stack((x+xd,np.sign(y)*yy,zz),-1)
        return v
    crow.shape_key_add(name='At rest')
    steps=12;period=6.387
    for i in range(steps):
        key=crow.shape_key_add(name='Flight %02d'%i,from_mix=False)
        key.data.foreach_set('co',pose(i*tau/steps).astype('f').ravel())
        for j in range(steps+1):
            key.value=1. if j%steps==i else .0
            key.keyframe_insert('value',frame=1287+period*j/steps)
        f=key.id_data.animation_data.action.fcurves.find(key.path_from_id('value'))
        for k in f.keyframe_points:k.interpolation='LINEAR'
        f.modifiers.new('CYCLES');f.update()
    bpy.context.view_layer.update()
    cam=shot(226)
    pos=cam.matrix_world@V((.75*(.664-.5),.5-.055,-cam.data.lens/36))
    dest=cam.matrix_world.translation+(pos-cam.matrix_world.translation)*(7.566*36./cam.data.lens)
    local=K.inverted()@dest
    print('INFO flight • high point',list(local),flush=True)
    crow.rotation_mode='QUATERNION'
    for j in range(-30,31):
        f=1287+j
        dt=j/24.;a=tau*j/period
        crow.matrix_world=K@T(local.x+dt*7.141,local.y+dt*.821,local.z+.027*cos(a)+dt*.59,.118-.116*dt)@R(-.136+.057*cos(a),'Y')@R(.146-.127*dt)
        for k in ('location','rotation_quaternion'):crow.keyframe_insert(k,frame=f)
    for f,h in [(1,True),(1261,False),(1315,True),(2501,True)]:
        crow.hide_render=crow.hide_viewport=h
        for k in ('hide_viewport','hide_render'):crow.keyframe_insert(k,frame=f)
    for f in crow.animation_data.action.fcurves:
        for k in f.keyframe_points:k.interpolation='CONSTANT' if f.data_path.startswith('hide') else 'LINEAR'
        f.update()
corvid()
