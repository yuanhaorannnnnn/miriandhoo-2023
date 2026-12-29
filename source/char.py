"""Lunch after a late swim. Split the skewers into hand-cut, pressed pieces.
Contact method, enamel and vegetables adapted from the fourth edition."""
from mathutils.bvhtree import BVHTree as KitchenBVH
def oval(B,p,dims,m,n=15):
    x,y,z=p;rx,ry,rz=dims
    lathe((x,y,z),[(rx*cos(t),rz*sin(t)) for t in np.linspace(-pi/2,pi/2,n//2+2)],m,n,B,ry/rx)
def lacquer():
    m=M('Grilled chicken')
    p=bsdf(m);n=Net(m,-3593,-2126,6)
    co=n.tc()
    rnd=n.attr('Coal and lime','Vector')
    fire,edge,chunk=n.split(rnd)
    clove=n.noise(co,158.,6.13,.683,.534)
    flake=n.noise(n.vx(co,(415,287,992)),1.236,3.311,.633,.268)
    flow=n.noise(n.vx(co,(180.,42.,232.)),1.,3.271,.713,.441)
    salt=n.noise(co,1540,2.27,.526,.257)
    fibre=n.noise(n.vx(co,(1441.,235.,1121.)),1.,3.41,.649,.618)
    spice=n.add(n.mul(flake,.28),n.add(n.mul(clove,.47),n.mul(flow,.25)))
    color=n.ramp(n.add(n.mul(spice,.899),n.mul(chunk,.107)),[(.148,'572205'),(.271,'793106'),(.426,'954413'),(.535,'ac6429'),(.643,'c39046'),(.733,'e5b36c'),(.815,'f7cf81')])
    blemish=n.add(n.mul(fire,.691),n.add(n.mul(spice,.559),n.mul(fibre,.221)))
    ash=n.map(blemish,.573,.79)
    speck=n.map(clove,.533,.648)
    blister=n.map(flake,.664,.832)
    char=n.math('MAXIMUM',ash,n.mul(speck,.731))
    burn=n.mix((.0073,.0036,.0019),(.119,.0193,.0041),n.map(salt,.771,.227))
    meat=n.mix(color,burn,char)
    pores=n.noise(co,738.,3.12,.638,.262)
    wire(p,0,n.mix(n.mix(meat,'732708',n.mul(blister,.87)),(.719,.308,.093),n.mul(n.mul(edge,pores),.316)))
    wet=n.map(flow,.253,.64,.843,.174)
    wire(p,'Roughness',n.add(n.map(pores,.166,.812,.211,.417),n.mul(char,.216)))
    wire(p,'Coat Weight',n.mul(wet,n.map(char,.14,.783,.753,.131)))
    wire(p,'Coat Roughness',n.map(spice,.19,.737,.121,.34))
    wire(p,'Subsurface Weight',.093);wire(p,'Subsurface Scale',.00094)
    norm=n.bump(n.mul(clove,.871),.001566,.784)
    norm=n.bump(flake,.000856,.717,norm)
    norm=n.bump(fibre,.000422,.769,norm)
    wire(p,'Normal',n.bump(pores,.000149,.551,norm))
    # A reflective glaze on the dressing, matte flecks of roasted peanut.
    for title in ('Peanut sauce','Chilli paste','Cucumber flesh','Shallots','Yellow enamel','Enamel lip / seaweed','Banana leaf','Bone china / warm ivory','Enamel • vanilla','Enamel • seafoam','Bamboo / fire-blackened grip','Steamed rice'):
        m=M(title);p=bsdf(m);n=Net(m,-1371,-1328,5)
        uv=n.tc();fleck=n.noise(uv,582,3.76,.711,.312)
        oil=n.noise(uv,116.4,4.176,.641,.482)
        if title.startswith(('Enamel','Yellow','Bone')):
            layer=n.map(oil,.218,.775,.166,.262)
            wire(p,'Normal',n.bump(fleck,.000087,.224,n.bump(oil,.000164,.288)))
            wire(p,'Roughness',layer)
            wire(p,0,n.mix(src(p.inputs[0]),n.map(fleck,.25,.661,.819,1.069),1.,'MULTIPLY'))
            wire(p,'Coat Roughness',n.mul(layer,.716))
            wire(p,'Coat Weight',.29)
        if title.startswith(('Peanut','Chilli','Banana','Shallots','Cucumber')):
            wire(p,'Roughness',n.map(oil,.191,.743,.117,.336))
            wire(p,'Coat Weight',n.map(oil,.194,.717,.62,.188));wire(p,'Coat Roughness',.123)
        if title.startswith('Steamed'):
            wire(p,'Normal',n.bump(fleck,.00196,.987))
            wire(p,'Subsurface Weight',.15);wire(p,'Subsurface Scale',.00162)
        if title.startswith('Bamboo'):
            wire(p,'Roughness',.572);wire(p,'Coat Weight',.0)
lacquer()
poultry=M('Grilled chicken')
skewer=M('Bamboo sticks')
porcelain=M('Bone china / warm ivory')
paste=M('Chilli paste')
crackle=M('Grilled ends / black cardamom')
coalstain=M('Bamboo / fire-blackened grip')
bamboo_tip=M('Bamboo / toasted neck')
chive=M('Chive tips')
grillcrumb=M('Peanut / toasted crumb')
grill=M('Toasted crumbs')
shallot=M('Shallots')
cucumbergreen=M('Cucumber peel')
cutcucumber=M('Cucumber flesh')
honeydew=M('Honeydew')
bok=M('Banana leaf')
mustardplate=M('Yellow enamel')
enamelrim=M('Enamel lip / seaweed')
steamrice=M('Steamed rice')
ricegrain=M('Rice grains')
curry=M('Peanut sauce')
"""Support solver shared by the produce stand and the lunch setting."""
def place_on_surface():
    """Collect the new geometry, then slide along -Z against real triangles.
    Stops on both sets of vertices (underside vs support and support vs underside).
    """
    top=[]
    def anchor():
        return len(verts),len(faces)
    def settle(mark,move=True,put=True,gap=.000013,exact=False):
        i,j=mark
        if exact:
            # Keep the triangulation used by both the contact solver and the
            # renderer. A nonplanar calyx can otherwise choose another diagonal.
            tri=[];mt=[];sm=[]
            for face,m0,s0 in zip(faces[j:],ids[j:],smooth[j:]):
                for l in range(1,len(face)-1):
                    tri.append((face[0],face[l],face[l+1]));mt.append(m0);sm.append(s0)
            faces[j:]=tri;ids[j:]=mt;smooth[j:]=sm
        a=np.asarray(verts[i:],dtype='f')
        faces0=[tuple(b-i for b in f) for f in faces[j:]]
        def geom():return KitchenBVH.FromPolygons(a,faces0)
        if move:
            lower=a.min(axis=0);upper=a.max(axis=0)
            mesh=geom();lift=-1.
            for lo,hi,t,b in top:
                if np.any(hi[:2]<lower[:2]) or np.any(lo[:2]>upper[:2]):continue
                for u,v,tree,pos in [(a,b,t,True),(b,a,mesh,False)]:
                    p=u[np.all((u[:,:2]>=v[:,:2].min(0))&(u[:,:2]<=v[:,:2].max(0)),axis=1)]
                    z0,d=(.32,-1) if pos else (-.1,1)
                    for x,y,z in p:
                        pt=tree.ray_cast((x,y,z0),(0.,0.,d))[0]
                        if pt is not None:
                            lift=max(lift,(pt.z-z) if pos else (z-pt.z))
            assert lift>-.3, mark
            a[:,2]+=lift+gap
            if exact:
                # Vertex casts miss edge-edge extrema. Resolve overlap with
                # bisection along gravity before accepting each new piece.
                nearby=[t for lo,hi,t,b in top if not(np.any(hi[:2]<lower[:2]) or np.any(lo[:2]>upper[:2]))]
                def crosses(dz):
                    q=a.copy();q[:,2]+=dz
                    bvh=KitchenBVH.FromPolygons(q,faces0,all_triangles=True)
                    return any(bvh.overlap(t)for t in nearby)
                if crosses(0.):
                    x0=.0; x1=.00025
                    while crosses(x1):
                        x1*=2
                        assert x1<.094
                    for _ in range(11):
                        trial=(x0+x1)*.5
                        if crosses(trial):x0=trial
                        else:x1=trial
                    a[:,2]+=x1+.000024
            verts[i:]=a.tolist()
        if put:top.append((a.min(0),a.max(0),geom(),a))
    return anchor,settle

def vessel(A,r,h,c,liquid,level):
    curve=[(.0,.046),(.371,.002),(.436,.002),(.466,.086),(.581,.151),(.716,.269),(.821,.501),(.986,.927),(1.,.989),(.989,1.),(.968,.97),(.926,.884),(.778,.553),(.662,.301),(.56,.216),(.391,.159),(.0,.156)]
    lathe((0,0,0),[(x*r,z*h) for x,z in curve],c,92,A)
    lathe((0,0,0),[(r*x,h*z) for x,z in [(.977,.891),(1.002,.946),(1.003,.991),(.991,1.017),(.966,.972),(.963,.94)]],enamelrim,92,A)
    # Follow the inner slope up to the meniscus, rather than cutting a cylinder through it.
    lip=level+.00045
    radius=r*(.778+(.926-.778)*(lip/h-.553)/(.884-.553))-.0002
    fill=[(r*x*.99,h*z+.0002) for x,z in reversed(curve[-5:])]
    lathe((0,0,0),fill+[(radius,lip),(radius-.0013,level),(0,level)],liquid,92,A)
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
        # Tapered end grain. Each piece has its own angle, four irregular
        # surfaces, a fold, a scored edge and a cut across the fibres.
        random1=random.Random(71517+71*j);uni=random1.uniform
        nt=47;nu=44;wf=uni(.81,1.55)
        count=(5,4,4,6)[j]
        seg=np.array([uni(.741,1.577)for _ in range(count)])
        cuts=-.077+np.r_[0,np.cumsum(seg)]*.151/np.sum(seg)
        slants=[(uni(-.313,.216),uni(-.253,.338))for _ in range(count+1)]
        for piece in range(count):
            x1,x2=cuts[piece:piece+2]
            a1,a2=slants[piece:piece+2]
            rows=[];q=[];phase=uni(0,tau)
            twist=uni(-.48,.623);r_y=uni(.0069,.00976);r_z=uni(.00671,.00918)
            seed=uni(.07,.925);fold=uni(-.189,.346);mark=uni(-.307,.351)
            browning=uni(.413,.927);asymmetry=uni(-.215,.213)
            for i in range(nt):
                u=i/(nt-1);t=sin((u-.5)*pi)
                L=(t+1)*.5
                a=(1-L)*a1[0]+L*a2[0];b=(1-L)*a1[1]+L*a2[1]
                row=[]
                for k in range(nu):
                    f=k*tau/nu
                    yaw=phase*.421+f+twist*t+.069*cos(3*f+1.41*t)
                    def roundoff(x):return copysign(abs(x)**.707,x)
                    contraction=(max(.0,cos((u-.5)*pi)))**.438
                    jagged=.042*cos(8*yaw+21*t)+.029*sin(16*yaw+18.3*t)+.093*sin(3*f-9*t+phase)
                    grain=1.+.119*cos(3*yaw+t+phase)+.112*sin(yaw+phase+t*2.261)+jagged
                    slit=exp(-((t-fold+.183*sin(f*2.4+phase))/.078)**2)
                    slash=exp(-((t-.724+mark+.17*cos(3*f+phase))/.057)**2)
                    grain*=1.-.302*slit-.226*slash
                    h=contraction*grain
                    yy=roundoff(cos(yaw))*r_y*h*(1+asymmetry*t)+.00073*sin(t*5+phase)
                    zz=roundoff(sin(yaw))*r_z*h+.00112*sin(t*4.1+phase)-.00058*cos(7*f+t)*contraction
                    px=lerp(x1+.00021,x2-.00021,L)+yy*a+zz*b+contraction*(.00071*sin(2*yaw+11*t)+.00051*sin(11*f-t))
                    if i==0 or i==nt-1:
                        yy,zz=.001478*cos(yaw),.001478*sin(yaw)
                        px=lerp(x1+.00027,x2-.00027,L)+a*yy+b*zz
                    row.append(B@V((px,yy,zz)))
                    rim=max(0.,1.-abs(h-.527)*2.34)
                    fire=exp(-((t+mark+.132*cos(yaw*3))/.149)**2)*browning
                    exposure=max(0.,roundoff(sin(yaw)))**.77
                    darken=(.191*exposure+.158*slit+.223*slash+.37*rim+fire)*(.743+.254*sin(f+.44*t+phase))
                    q.append((min(1.,darken+.117*grain),max(0.,abs(t)-.91)*11.,seed))
                rows.append(row)
            sear_data.append((len(verts),q))
            grid(rows,poultry,True,True,True)
            # A couple of rolled peelings attached to the top of each bite.
            for b in range(3):
                ia=random1.randint(11,31);ka=random1.randrange(nu)
                path=[]
                for f in range(-5,7):
                    p=rows[ia+f][(ka+f//3)%nu]
                    path.append(p)
                pipe(path,uni(.000125,.000309),grill if b%2 else crackle,n=5)
            # Small spherical fragments cling at the transition to the crust.
            for q in range(36):
                ia=random1.randint(8,nt-7);ka=random1.randrange(nu)
                point=rows[ia][ka];d=uni(.000126,.000694)
                oval(I,point,(.931*d,1.3*d,.811*d),random1.choice([grillcrumb,grill,crackle,grillcrumb,grillcrumb]),6)
    # Lift two of the skewers onto the first layer rather than cut across it.
    for j,(x,y,theta,tilt) in enumerate([(.002,-.0177,-.039,.113),(.003,.006,-.017,.101),(.006,.028,.014,.113),(-.007,-.0016,-.093,.014)]):
        mark=marker()
        skewer_piece(tray@T(x,y,0,theta)@R(tilt,'Y'),j)
        settle(mark,gap=.000066,exact=True)
        ends=np.array(verts[mark[0]:mark[0]+48]).reshape(4,12,3).mean(1)[::3]
        print('INFO skewer',j,np.round(ends,4).tolist(),flush=True)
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
        settle(q,exact=True)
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
        settle(q,exact=True)
    for i in range(3):
        q=marker();C=tray@T((.018,-.053,.003)[i],(.08,.041,.046)[i],0,.68+i*.91)@R(.35)
        for j in range(3):
            row=[]
            for r,z in [(.008,.0),(.009,.0011),(.010,.0055),(.01,.008)]:
                row.append([C@V(((r+.00124*j)*cos(a),(r+.00124*j)*sin(a),z))for a in np.linspace(-1.26,.96,18)])
            grid(row,shallot)
        settle(q,exact=True)
# Reuse the existing object's local origin, material assignments and camera poses.
sear_data=[]
old_plate=O('Beach table / Satay')
start(old_plate.matrix_world.copy())
satay(T(.257,-.013,-.00104,pi/2+.037))
new_plate=finish('Hawker / At the grill')
br=np.full((len(verts),3),.143,'f')
for k0,a0 in sear_data:br[k0:k0+len(a0)]=a0
attr(new_plate.data,'Coal and lime',br,'FLOAT_VECTOR')
replace_mesh(old_plate,new_plate.data)
D.objects.remove(new_plate,do_unlink=True)
