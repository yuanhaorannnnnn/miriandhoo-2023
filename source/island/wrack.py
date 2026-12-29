"""Low armour stone, tide line, litter from the tree canopy.
The stone traces are digitised from the brochure's overhead. Individual blocks,
wash, shells, fallen leaves and quiet paths are seeded visual approximations.
"""
group("Shore / Stone, sand and strandline")
strandstate=rng.getstate()
rng.seed(1961312)
def rockshader(title,c0,c1):
    m=mat(title,c0,.721,0,c1,(3.5,4.11,2.47),.112)
    coords=next(o for o in nt.nodes if o.type=='TEX_COORD')
    n=node("TexNoise",-637,-531,Scale=35.5,Detail=5.1,Roughness=.711,Distortion=.333)
    link(coords,n,0,"Object")
    bp=next(o for o in nt.nodes if o.type=='BUMP')
    texturebump=node("Bump",-134,-526,Strength=.68,Distance=.0176)
    link(n,texturebump,'Height');link(bp,texturebump,'Normal');link(texturebump,bs,'Normal')
    sep=node("SeparateXYZ",-681,317);link(coords,sep,0,'Object')
    ramp0=next(o for o in nt.nodes if o.type=='VALTORGB')
    wave=node("Math",-453,336);wave.operation='MULTIPLY_ADD'
    link(n,wave,0);wave.inputs[1].default_value=.135;link(sep,wave,2,2)
    dark=node("MixRGB",-62,226);dark.blend_type='MULTIPLY';dark.inputs[0].default_value=1.
    link(ramp0,dark,1)
    mapcurve(wave,dark,2,[(.123,(.216,.302,.254)),(.403,(1.,1.,1.))],-303,637)
    link(dark,bs,0)
    mapcurve(wave,bs,'Roughness',[(.11,.213),(.403,.84)],-127,433)
    return m
blocks=[rockshader("Armour / "+n,a,b) for n,a,b in [
    ("Intertidal","393633","716654"),("Strata","575042","978b78"),
    ("Basalt","38363a","706f67"),("Coralline","614f43","b2a48e")]]
def chip(B,w,d,h,material):
    # Small pieces of shell. Match adjacent ring angles rather than noisy spheres.
    n=rng.randint(6,9)
    ar=[(j+U(-.233,.224))*tau/n for j in range(n)]
    xy0=[(cos(a)*U(.827,1.223)*w,sin(a)*U(.868,1.129)*d) for a in ar]
    rows=[]
    for r,b in [(.75,-1.16),(1.,-.32),(.74,.47),(.44,.816)]:
        offx=U(-.195,.163)*w;offy=U(-.181,.148)*d
        rows.append([B@V((offx+x*r*U(.888,1.136),offy+y*r*U(.885,1.128),h*(b+U(-.172,.185)))) for x,y in xy0])
    for jj in range(3):
        grid(rows[jj:jj+2],material,jj==1,True)
    add(rows[-1],[tuple(range(n))],material)
    add(rows[0],[tuple(range(n-1,-1,-1))],material)
def rockbase(divisions):
    import bmesh
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=divisions,radius=1.0)
    bm.verts.index_update()
    pts=np.array([a.co[:] for a in bm.verts],dtype='f')
    tris=[tuple(p.index for p in f.verts) for f in bm.faces]
    bm.free()
    return pts,tris
stones={i:rockbase(i) for i in [3,4]}
squall_rng=np.random.default_rng(12084)
def fragment(B,w,d,h,material,n):
    pts,tris=stones[n]
    # Round off the sharp edges of a random intersection of joint planes.
    rnd=squall_rng
    axes=np.r_[np.eye(3),-np.eye(3),rnd.uniform(-1.,1.,(6,3))]
    axes+=rnd.normal(0,.126,axes.shape)
    axes/=np.linalg.norm(axes,axis=1)[:,None]
    axes*=rnd.uniform(.81,1.236,(len(axes),1))
    power=rnd.uniform(8.,16.)
    rr=np.sum(np.maximum(0,pts@axes.T)**power,axis=1)**(-1./power)
    # Erosion across the grains, with chipped corners and finer shale at the base.
    roughed=pts@(rnd.normal(0.,1.,(3,4))*[3.41,6.471,11.45,19.74])
    rr+=np.sin(roughed+rnd.uniform(0.,tau,(1,4)))@np.array([.038,.033,.023,.016])
    rr+=rnd.normal(0.,.011,len(rr))
    local=pts*rr[:,None]*np.array([w,d,h])
    local[:,2]+=.018*np.cos(local[:,1]*14.42+local[:,0]*4.66)
    world=local@np.array(B.to_3x3()).T+np.array(B.translation)
    add(world.tolist(),tris,material,True)
def groyne():
    stack=[
      ('North fork',[(467,158),(479,173),(491,158)],1.25,.446),
      ('North stem',[(479,173),(481,179)],.89,.157),
      ('North head',[(705,103),(721,118)],1.1,.264),
      ('Dive',[(329,147),(351,191)],1.037,.311),
      ('Jetty',[(181,266),(181,247),(215,211)],1.563,.387),
      ('Inner revetment',[(750,153),(767,166),(782,195),(777,218),(761,242),(734,263)],1.449,.524),
      ('Channel',[(278,346),(302,362),(325,370)],1.17,.151),
      ('South fork',[(526,379),(536,367),(549,378)],1.166,.378),
      ('Bougainvillea',[(536,369),(536,361)],.938,.221),
      ('South reach',[(653,372),(669,356),(687,361)],1.08,.341),
      ('Beach groyne',[(668,356),(666,348)],.933,.266),
      ('Leeward',[(557,379),(611,377),(643,371)],.986,-.198),
      ('Pearl',[(375,390),(398,388),(413,387)],1.089,-.019)]
    for title,trace,width,top in stack:
        start(N);line0=route(trace);length=arclen(line0)
        for j in range(1+int(length[-1]/.577)):
            dd=j*.577
            p=interp(line0,length,dd)
            dir0=(p-interp(line0,length,dd-.196)).normalized()
            v=V((-dir0.y,dir0.x))
            offset=U(-.287,.28)
            rag=.082*sin(1.3*dd)+.079*sin(.64*dd+.57)+U(-.102,.115)
            for k in [0,1,-1,2,-2]:
                if abs(k)==2 and U(0,1)<.411:continue
                q=p+v*(width*(.484*k+offset+U(-.196,.179)))+dir0*U(-.315,.316)
                # Keep boulder tips submerged where the trace meets the boat ramp.
                if title=='Dive' and j>.783*length[-1]/.577:continue
                z=top+rag-.246*(abs(k)**1.124)
                if level(q)>z+.17:continue
                size=U(.261,.539)*(1.258 if not k else 1.096 if abs(k)<2 else .878)
                B=T(*q,z-.736*size,U(-pi,pi))@R(U(-.42,.432))@R(U(-.508,.429),'Y')
                fragment(B,size,size*U(.641,1.438),size*U(.682,1.127),pick(blocks),4 if title in ("North fork","North stem","South fork","Inner revetment") and abs(k)<2 else 3)
        if verts:finish("Groyne / "+title)
groyne()
def strand_curve(trace,spacing):
    # The contour is clockwise, with the outward normal on the left.
    line0=[V(p) for p in trace];line0.append(line0[0])
    length=arclen(line0);n=ceil(length[-1]/spacing)
    for j in range(n):
        d=j/n*length[-1]
        p=interp(line0,length,d);direction=(interp(line0,length,d+.147)-interp(line0,length,d-.149)).normalized()
        norm=V((-direction.y,direction.x))
        q=p.copy()
        for k in range(4):
            delta=level(q,coast_d)
            if -2.9<delta<-2.4 and level(q)<0:break
            q-=norm*min(1.12,max(-1.12,delta))*.887
        yield q,norm,direction
def edge_water():
    # A fine web of white water lies on top of shallow shore ripples. The foam
    # has a second, slower motion; neither the sand nor the waterline are a plane.
    ln=list(strand_curve(coastxy,.255))
    ln.append(ln[0])
    ar=np.array([[*q,*v] for q,v,k in ln],dtype='f')
    u=np.linspace(0.,1.,len(ar),dtype='f')*len(ar)*.255
    for k in range(2):
        t,w=np.meshgrid(u,np.linspace(-1,1,13,dtype='f'))
        a=values(t,w,3.541,456+k);b=values(t,w,.667,37+k);c=values(t,w,.231,673)
        d=values(t,w,16.57,232+k)
        ridge=.309+.144*a+.132*b+.048*c+.354*d+.668*k
        off=ridge+w*(.286+.061*b+.033*c+.162*a)*(.824 if not k else 1.136)
        x=ar[:,0]+ar[:,2]*off;y=ar[:,1]+ar[:,3]*off
        strand=ss(.051+.216*k,.721,.861*a+.435*b+.378*c+.299*d)
        crest=(1-np.abs(w))**.616
        z=.017+.052*strand*crest+.024*b+.012*c-.036*k
        rgba=np.ones((*x.shape,4),dtype='f')
        rgba[:,:,:3]=((.085+.821*strand)*crest)[:,:,None]
        o=numeric_surface("Strand / Wash "+str(k+1),N,x,y,z,spume,rgba)
        o.visible_shadow=False
        o.shape_key_add(name="Slack")
        for sign in [-1,1]:
            key=o.shape_key_add(name='Bore' if sign==1 else 'Retreat')
            push=sign*(.196+.147*a+.11*b+.051*c)
            co=np.stack([x-ar[:,2]*push,y-ar[:,3]*push,z+.029*sign*strand],axis=2)
            key.data.foreach_set('co',co.astype('f').ravel())
            for f in range(-20,2440,18):
                key.value=.5+.474*cos(f*tau/(121+k*35)+(sign-1)*1.571)
                key.keyframe_insert("value",frame=f)
edge_water()

def sit_on_sand(p,az,lower=.0):
    x,y=p[:2]
    z=level((x,y))-lower
    n=V((level((x-.15,y))-level((x+.15,y)),level((x,y-.15))-level((x,y+.15)),.3)).normalized()
    return T(x,y,z)@n.to_track_quat('Z','Y').to_matrix().to_4x4()@T(a=az)
dryleaf=[mat('Beach litter / leaf '+str(i),a,.683,0,b,(34,18,28),.0011)
         for i,(a,b) in enumerate([('5c3920','a16830'),('786441','cbab68'),('6d6126','a68942'),('3d4122','75623d'),('99623f','b99872')])]
shells=[mat('Shingle / shell '+str(i),a,.632,0,b,(98,121,144),.0009)
        for i,(a,b) in enumerate([('8a704d','d6bd99'),('c8aa7f','fef5de'),('b99b89','f7d9cc')])]
dried=mat('Dried stems','593628',.76,0,'ac9361',(62,13,19),.0011)
def fallen(C,length,w,high=False):
    m=pick(dryleaf)
    rows=[]
    a=U(-.57,.691);cu=U(.066,.119);r=U(-.061,.072)
    for j in range(10 if high else 6):
        u=j/(9 if high else 5)
        x=(u-.499)*length
        bias=r*length*(4*u-2)**2*.251
        wid=w*abs(sin(pi*u))**(.55 if high else .685)*(.781+.349*u)
        edge=length*(.023+cu*(2*u-1)**2+.012*sin(11*u))
        row=[]
        for v in ([-1,-.54,-.098,.0,.098,.54,1] if high else [-1,0,1]):
            z=edge+wid*(abs(v)*.143+a*v*(u-.386)+.194*v*v*v*sin(4*u))
            row.append(C@V((x,bias+v*wid,z)))
        rows.append(row)
    grid(rows,m,True,False,True)
    if high:
        pipe([row[3]+V((0,0,.000571)) for row in rows],.000681,pick(dryleaf),n=4)
        rod((-.589*length,bias,.014),C.inverted()@rows[0][3],.00118,dried,5,C)
def conch(C,l):
    rows=[]
    for k in range(6):
        r=k/5
        row=[]
        for j in range(15):
            a=(j-7)*.116
            rad=r*l*(1+.037*(j%2))
            row.append(C@V((rad*sin(a),rad*cos(a),l*(.054+.27*sin(r*2.67)*cos(1.672*a)+.036*(j%2)))))
        rows.append(row)
    grid(rows,pick(shells),True)
def sprig(C,l):
    a=U(-.51,.591)
    pipe([C@V((l*(t-.5),a*l*t*t*.232,.002+.003*sin(t*tau))) for t in np.linspace(0.,1.,7)],min(.0034,.014*l),dried,n=5)
def shingle():
    start(N)
    for p,n,v in strand_curve(coastxy,.731):
        if U(0,1)<.4:continue
        z=U(.877,1.673)
        for j in range(rng.randint(1,6)):
            q=p-n*(z+U(-.276,.18))+v*U(-.629,.698)
            if not .088<level(q)<.85:continue
            C=sit_on_sand(q,U(-pi,pi),-.0004)
            if j==0 and U(0,1)<.56:
                sprig(C,U(.047,.234))
            elif j==1:fallen(C,U(.063,.174),U(.018,.058))
            elif j==2 and U(0,1)<.481:conch(C,U(.019,.054))
            else:
                w=U(.006,.029)
                chip(C,w,.641*w,.464*w,pick(shells))
    finish("Wrack / Shells and coral chips")
    # Keep the centre of the tended path clear, more scattered leaves near its edges.
    start(N)
    for index,path in enumerate([spine[:178],upper]+additional[:4]):
        length=arclen(path)
        for u in np.arange(1,length[-1]-.491,.552):
            if U(0,1)<(.179 if not index else .426):continue
            p=interp(path,length,u);v=(interp(path,length,u+.25)-p).normalized()
            n=V((-v.y,v.x))
            r=pick([-1,1])*U(.97,1.794) if U(0,1)<.809 else U(-1,1)
            center=p+n*r
            for k in range(1+(rng.randint(0,5) if abs(r)>1.33 else 0)):
                q=center+v*U(-.313,.29)+n*U(-.216,.224)
                h=level(q)
                if h<1.153:continue
                C=sit_on_sand(q,U(-pi,pi),-.000197)
                if U(0,1)<.192:sprig(C,U(.051,.175))
                else:
                    l=U(.047,.173)
                    fallen(C,l,l*U(.124,.391),k==0 and not index)
    finish("Coconut walk / Fallen leaves")
    # Small pockets below beach palms
    start(N)
    for A0,arr0 in [(K,[(13.131,12.534),(11.102,16.278),(7.405,11.217),(6.741,12.216),(-7.096,13.137),(11.097,2.936)]),
                     (P,[(-19.012,21.332),(14.411,9.504),(17.591,9.74),(17.422,23.518)]),
                     (northcamera,[(6.972,6.65),(-4.344,8.626),(1.237,11.247)])]:
        for x,y in arr0:
            center=N.inverted()@A0@V((x,y,0))
            for k in range(38):
                q=V(center[:2])+unit(U(0,tau))*U(.096,4.796)
                C=sit_on_sand(q,U(-pi,pi),-.00016)
                if k%6==0:conch(C,U(.019,.052))
                elif k%4==0:sprig(C,U(.04,.221))
                else:
                    l=U(.042,.162)
                    fallen(C,l,l*U(.081,.382),True)
    finish("Shady beach / Palm litter")
shingle()
# The first two positions are along the actual strand. The third sights the terrace.
still("97 At the strand",N,(*xy(520,368),1.353),(*xy(436,365),1.761),39,(0,-.036))
still("98 Coral bank",N,(*xy(469,168),1.316),(*xy(481,166),.519),33)
still("99 To the beach",K,(2.839,17.793,1.151),(.841,3.328,1.961),33)
def foundcamera(nm):
    return next(o for o in s.objects if o.type=='CAMERA' and o.name.split()[0]==nm)
# Refine the vantage point without moving the island.
foundcamera("01").data.shift_x=.0237
foundcamera("01").data.shift_y=-.0311
rng.setstate(strandstate)

