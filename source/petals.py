"""A strand of sand between two paths. Discarded flowers tip to the actual 
mesh, with three supports rather than a centre point buried in an ideal plane.
Their presence is an artistic inference, not a claim on species or planting."""
if 'point_at' not in globals():part('stations')
use('V  /  The sand under the trees')
def faces_on_sand():
    G=O('Island / Beach and paths')
    rng=random.Random(24651)
    U=rng.uniform
    def zground(x,y):
        hit,at,n,idx=G.ray_cast((x,y,4.5),(0,0,-1),distance=8.)
        assert hit
        return at.z
    def ground(p):return V((p.x,p.y,zground(p.x,p.y)))
    def put(first,Q,bi=.00024):
        # First rigid contact. Then take up a few tenths in soft sand.
        values=[Q@pt for pt in verts[first:]]
        lo=min(p.z for p in values)
        offset=min(p.z-zground(p.x,p.y)for p in values if p.z<lo+.008)
        for i,p in enumerate(values,first):
            p.z-=offset+bi
            verts[i]=p
    def settle(first,Q):
        # Rest on two petal edges and the throat instead of balancing on
        # a single stem. Maximise the minimum height with a fixed centre of
        # mass, then resolve the exact support using a ray against the sand.
        pp=np.asarray(verts[first:],dtype='d')@np.asarray(Q.to_3x3()).T
        centre=np.mean(pp,axis=0)
        xy=Q.translation.xy
        X,Y=xy
        pitch=(zground(X+.028,Y)-zground(X-.028,Y))/.056
        slope=(zground(X,Y+.028)-zground(X,Y-.028))/.056
        down=np.array([-pitch,-slope,1.])
        pp-=centre
        for step in (.39,.217,.114,.057,.026,.014,.007,.003,.0013,.0007):
            def rotate(t,s):
                return np.array(R(t,'X').to_3x3())@np.array(R(s,'Y').to_3x3())
            variants=np.array([rotate(i*step,j*step)for i in (-1,0,1)for j in (-1,0,1)])
            level=pp@(variants@down).T
            q=variants[np.argmax(np.min(level,axis=0))]
            pp=pp@q
        for i,p in enumerate(pp+centre,first):verts[i]=V(p)
        put(first,T(*Q.translation),.00116)
    def matt(name,cols,petal=False):
        m=basic(name,cols[1],.57)
        g=Net(m,-1948,-968,6)
        p=bsdf(m)
        a,b,c=g.split(g.attr('Fall','Vector'))
        fuzz=g.noise(g.tc(),412.,3.75,.582,.491)
        stain=g.noise(g.tc(),36.31,5.7,.571,.333)
        vein=g.noise(g.xyz(g.mul(a,19.),g.mad(b,87.,g.mul(a,-36.)),c),1.,3.3,.492,.8)
        yaw=g.math('ABSOLUTE',b)
        y=g.add(g.add(g.mul(yaw,.111),a),g.mad(fuzz,.246,-.11)) if petal else g.add(g.add(g.mul(a,.13),g.mul(yaw,.168)),g.add(g.mul(stain,.5),g.mul(c,.341)))
        pigment=g.ramp(y,list(zip([.0,.29,.573,.92] if petal else [.0,.417,.626,.844],cols)))
        rot=g.map(g.add(g.mul(stain,.61),g.add(g.mul(fuzz,.221),g.mul(yaw,.169))),.601,.737)
        pigment=g.mix(pigment,('b66b2e' if petal else '482a16'),g.mul(rot,g.mad(c,.694,.113)))
        back=g.map(vein,.143,.764,.715,1.192)
        base=g.mix(pigment,back,.336 if petal else .736,'MULTIPLY')
        wire(p,0,base);wire(p,'Normal',g.bump(fuzz,.000124,.476,g.bump(vein,.000148,.379)))
        wire(p,'Roughness',g.map(stain,.261,.719,.314,.553))
        tr=g.new('BsdfTranslucent');wire(tr,0,base)
        wire(first(g.nodes,'OUTPUT_MATERIAL'),0,g.shad(p.outputs[0],tr.outputs[0],.318 if petal else .229))
        return m
    flowers=matt('Plumeria • cream and saffron',('e99012','ffce25','fff3c2','fffbef'),True)
    fallen=matt('Calophyllum • folded leaf',('52532a','958136','ae6629','794520'))
    stalk=basic('Dried stamen and straw','9a713b',.618)
    old=basic('Fruit of the laurel','4f331b',.653)
    start(N);uvw=[]
    def flush(c):uvw.extend([(.13,.31,c)]*(len(verts)-len(uvw)))
    def frangipani(at,side,yaw,pitch,sp,seed):
        p=ground(point_at(at,side,0))
        offset=len(verts)
        for j in range(5):
            Q=T(a=j*tau/5+U(-.09,.09))
            angle=U(-.096,.127)
            r0=U(.0356,.0447);w=U(.0127,.0166);roll=U(-.15,.25)
            rows=[]
            for i in range(23):
                t=i/22
                width=w*(sin(pi*(t**1.261*.998+.001))**.543+.29*(1.-t))
                row=[]
                for k in range(15):
                    u=k/7-1
                    y=width*u+.008*t**1.83-.002*t
                    x=.00136+r0*t+width*u*.26
                    z=.0094*(1-exp(-t*6.8))-.006*t**4+.00571*sin(t*pi)+r0*t*angle
                    z+=width*(-.34*u+.35*u*u+t*u*roll)+.0015*sin(2.36+t*6.3+1.93*u)*t
                    row.append(Q@V((x,y,z)))
                    uvw.append((t,u,seed))
                rows.append(row)
            grid(rows,flowers,True,rev=True)
        lathe((0,0,0),[(0,-.018),(.00278,-.017),(.00241,-.014),(.003,-.004),(.00452,.00056),(.0035,.00147),(.0025,-.001),(.001,-.007),(0,-.008)],flowers,12)
        flush(seed)
        Q=T(*p,yaw)@R(pitch,'Y')@R(U(-.239,.239))@Matrix.Scale(sp,4)
        settle(offset,Q)
        return p
    centre=frangipani(323.749,1.443,.834,.817,1.085,.088)
    frangipani(323.956,1.297,1.279,2.431,.857,.691)
    frangipani(323.377,1.69,.54,2.688,1.014,.929)
    for at,side in [(321.932,-1.29),(318.967,1.255),(320.079,.81),(326.469,1.679),(312.82,-.922),(312.53,-1.6),(308.264,-1.21),(307.332,-1.452),(516.72,.928),(519.711,1.74),(521.547,1.29),(614.14,-1.567)]:
        frangipani(at,side,U(-pi,pi),U(.628,2.439),U(.69,1.141),U(.26,.99))
    k=0
    for lo,hi,n in [(302,330,256),(322,325,31),(513,526,78),(575,587,37),(608,624,83)]:
        for _ in range(n):
            side=rng.choice([-1,1])*(.518+1.409*U(.0,1.)**.367)
            p=ground(point_at(U(lo,hi),side,0))
            if (centre-p).length<.12:continue
            offset=len(verts)
            Q=T(*p,U(0,tau))@R(U(-.121,.121),'Y')@R(U(-.169,.169))
            kind=U(0,1);c=U(.017,.996)
            if kind<.49:
                u=U(.049,.116);v=u*U(.153,.317);curl=U(-.13,.276);skew=U(-.089,.122)
                rows=[];rib=[]
                for i in range(13):
                    t=(i+.03)/12.07
                    row=[]
                    for z in (-1.,-.648,-.318,-.026,.0,.033,.311,.68,1.):
                        w=(sin(t*pi)**.712)*v
                        x=u*t; y=w*z+skew*u*sin(pi*t)
                        h=(.17*abs(z)+curl*z+.237*z*z)*w+.71*abs(curl)*u*(1.-sin(pi*t))
                        h+=u*.026*sin(8.*t+z)*abs(z)
                        row.append(V((x,y,h)))
                        if z==0:rib.append(V((x,y,h+.00036)))
                        uvw.append((t,z,c))
                    rows.append(row)
                grid(rows,fallen,True,rev=True)
                pipe([V((-.014,.003,rib[0].z+.00012))]+rib,.000485,stalk,n=5)
            elif kind<.78:
                length=U(.034,.221)
                pipe([V((i*length/9,.009*sin(pi*i/9),.0043*sin(1.177+i*.692)))for i in range(10)],U(.00047,.00146),stalk,n=5)
            else:
                r=U(.0024,.0063)
                lathe((0,0,0),[(r*sin(j*pi/6),-r*.861*cos(j*pi/6))for j in range(7)],old,8,sy=.72)
            flush(c);put(offset,Q,U(.00039,.00109));k+=1
    ob=finish('Shore path / The wind brought these')
    attr(ob.data,'Fall',uvw,'FLOAT_VECTOR')
    print('INFO path litter',k,centre[:],len(verts),flush=True)
    use('V  /  Standing and sitting')
    preview('272 Five petals',N,point_at(323.386,1.196,.261),centre+V((0,0,.0197)),68,10,fstop=5.63)
    preview('273 A pause',N,point_at(323.021,1.109,.373),centre+V((0,0,.0197)),61,10,fstop=4.35)
    o=shot(267);o.data.dof.focus_distance=(N@centre-o.location).length-.007
    o.rotation_euler=(N@(centre+V((0,0,.027)))-o.location).to_track_quat("-Z","Y").to_euler()
    preview('274 Above the flowers',N,point_at(321.987,.203,1.582),point_at(323.93,1.14,.0),57,10,fstop=5.62)
faces_on_sand()
