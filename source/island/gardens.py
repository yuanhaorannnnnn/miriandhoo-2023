"""Instanced wind-shaped coastal planting. Dimensions of the meshes are in metres.
Seeded variants are linked, with real displaced leaf blades and scanned palm bark.
"""
group("Island  /  Palms and littoral gardens")
garden_random_state=rng.getstate()
rng.seed(18122023)
def comp(op,a,b=None,x=0,y=0):
    n=node("Math",x,y);n.operation=op
    for j,item in enumerate((a,b)):
        if item is None:continue
        if isinstance(item,(float,int)):n.inputs[j].default_value=item
        elif isinstance(item,tuple):link(item[0],n,j,item[1])
        else:link(item,n,j)
    return n
def tissue(name,a,b,stems,nerves=15,gloss=.443,cuticle=.08):
    m=mat(name,a,gloss)
    # Surface coordinates are laid down while growing the actual lamina.
    at=node('Attribute',-1658,213);at.attribute_name="Blade"
    sep=node('SeparateXYZ',-1451,249);link(at,sep,0,'Vector')
    distance=comp('ABSOLUTE',(sep,1),x=-1236,y=194)
    bend=comp('POWER',distance,1.632,-1056,0)
    tilt=comp('MULTIPLY',bend,-.138,-893,11)
    accel=comp('ADD',tilt,(sep,0),-699,18)
    scale=comp('MULTIPLY',accel,nerves*tau,-533,21)
    ripple=comp('SINE',scale,None,-357,33)
    tc=node('TexCoord',-1694,598)
    n=node('TexNoise',-1469,587,Scale=14.35,Detail=4.1,Distortion=.86,Roughness=.717)
    link(tc,n,0,'Object')
    rnd=node('ObjectInfo',-1378,864)
    spot=comp('MULTIPLY',n,.58,-1217,561)
    plantcolour=comp('MULTIPLY',(rnd,'Random'),.171,-1135,839)
    deviation=comp('MULTIPLY',(sep,2),.268,-1215,385)
    mix0=comp('ADD',spot,deviation,-1011,520)
    variation=comp('ADD',mix0,plantcolour,-826,573)
    tint=node("MixRGB",-131,527);tint.inputs[2].default_value=color(stems)
    mapcurve(variation,tint,1,[(.193,a),(.756,b)],-546,586)
    fine=comp("MULTIPLY",ripple,.076,-189,-32)
    rib=comp("SUBTRACT",1.,comp("MULTIPLY",distance,20.7,-803,270),-633,265)
    rib.use_clamp=True
    structure=comp("ADD",rib,fine,2,141)
    link(structure,tint,0)
    h=node("Bump",53,-175,Strength=.25,Distance=.00065)
    link(structure,h,'Height')
    bs.location=(301,84);link(h,bs,'Normal')
    bs.inputs['Coat Weight'].default_value=cuticle;bs.inputs['Coat Roughness'].default_value=.286
    link(tint,bs,0)
    translucent=node("BsdfTranslucent",294,557);link(tint,translucent,0)
    t=node("MixShader",569,369);t.inputs[0].default_value=.236
    link(bs,t,1);link(translucent,t,2)
    out=next(o for o in nt.nodes if o.type=="OUTPUT_MATERIAL");out.location=(811,365);link(t,out,0)
    return m
def coco_bark():
    m=mat("Cocos / long scars",'705e48',.649)
    coord=node('Attribute',-955,-127);coord.attribute_name="Blade"
    def lookup(kind,y):
        im=texture('palm_tree_bark',kind,coord,-715,y)
        link(coord,im,0,'Vector');return im
    t=lookup("diff",338)
    val=node('RGBToBW',-438,343);link(t,val,0)
    mapcurve(val,bs,0,[(.045,'3d2c24'),(.62,'c7bfa6'),(.251,'827764')],-179,334)
    rough=lookup("rough",63);link(rough,bs,'Roughness')
    im=lookup("nor_gl",-237)
    h=node('NormalMap',-169,-289,Strength=.729);h.uv_map='Stem';h.space='TANGENT'
    link(im,h,'Color');link(h,bs,'Normal')
    return m
fern=tissue("Sea lettuce • sunlit",'213909','88a840','bad065',11)
jadeleaf=tissue("Laurel • mist",'0d301c','567738','90a652',22)
lemonleaf=tissue("Beach lettuce • tips",'2f591d','b7c543','e2cd79',14)
fresh=tissue("Pisonia • young",'104016','699f32','bbd569',15)
waxyleaf=tissue("Calophyllum • waxy",'12301a','688639','beba56',26,.382,.15)
cocoleaf=tissue("Coconut • outer",'12341e','6e8939','a8ac49',7,.464)
paleleaf=tissue("Coconut • opening frond",'3d5714','8fa43e','c3b462',6,.478)
halm=tissue("Dry inflorescence",'432712','996632','b89964',7,.546)
streak=tissue("Pandanus • spines",'203c0d','9aba47','c9c36b',6,.515)
plume=tissue("Ti • burgundy",'300f0d','8f2731','c15444',13,.389,.139)
stemgreen=mat("Rachis • fibrous",'566124',.676,0,'9a9c63',(6,21,6),.0022)
husk=mat("Coconut • old husk",'34251a',.827,0,'977248',(35,34,13),.0041)
scar=mat("Coconut • lenticels",'312721',.769,0,'786a56',(15,21,26),.0021)
kernel=mat("Drupe",'4d5616',.463,0,'939833',(13,13,4),.0015)
bole=coco_bark()
broadbark=mat("Laurel • bark",'372920',.824,0,'766958',(28,27,5.3),.0119)
petal=mat("Half flower",'efebe0',.72)
pollen=mat("Pollen",'efba52',.552)
def starttree(B=I):
    global local_uv
    start(B)
    local_uv=[]
def mapped(rows,material,uvs):
    p0=len(verts)
    grid(rows,material,True)
    local_uv.append((p0,len(verts),uvs))
def endtree(title):
    o=finish(title)
    attr=o.data.attributes.new('Blade','FLOAT_VECTOR','POINT')
    buf=np.zeros((len(verts),3),dtype='f')
    for a,b,values0 in local_uv:buf[a:b]=values0
    attr.data.foreach_set('vector',buf.ravel())
    if any(m is bole for m in o.data.materials):
        uv=o.data.uv_layers.new(name="Stem")
        vi=np.empty(len(o.data.loops),dtype='i')
        o.data.loops.foreach_get("vertex_index",vi)
        uv.data.foreach_set("uv",buf[vi,:2].ravel())
        o.data.update()
    return o
def shoot(root,angle,beta,L,width,material,bend=.413,roll=0,n=8,dense=True,seed=None):
    forward=V((cos(angle),sin(angle),0))
    span=V((-forward.y,forward.x,0));up=V((0,0,1))
    curve=U(-.17,.17);noise0=U(0,tau)
    scar0=U(.03,.961) if seed is None else seed
    rows=[];coord=[]
    for j in range(n):
        t=j/(n-1)
        slope=beta-bend*t
        p=root+forward*(L*t*cos(slope))+up*(L*t*sin(slope))+span*(L*curve*t*t)
        normal=up*cos(slope)-forward*sin(slope)
        profile=(.011+sin(pi*t**1.282)**.628)*width*(.91+.091*cos(5*t+noise0))
        row=[]
        for k in ((-1,-.46,0,.46,1) if dense else (-1,0,1)):
            ext=profile*k*(1.0+.073*sin(17*t+3*k+noise0))
            offset=profile*((roll+curve*t)*k+.182*abs(k)+.046*(abs(k)**2)*sin(t*20.0+noise0))
            row.append(p+span*ext+normal*offset)
            coord.append((t,k,scar0))
        rows.append(row)
    mapped(rows,material,coord)
def coco_frond(C,angle,L,startangle,drop,age):
    # Tangent changes continuously; low, heavy pinnae bow with gravity.
    axis=V((cos(angle),sin(angle),0))
    transverse=V((-axis.y,axis.x,0));Zup=V((0,0,1))
    wind=U(-.126,.126);split=U(.744,.943)
    dry=age>.826 and U(0,1)<.31
    m=halm if dry else cocoleaf if age>.172 else paleleaf
    def axispoint(t):
        b=startangle-drop*t
        return C+axis*L*(sin(startangle)-sin(b))/drop+Zup*L*(cos(b)-cos(startangle))/drop+transverse*(wind*L*t*t)
    for j in range(11):
        t=j/11
        rod(axispoint(t),axispoint((j+1)/11),.042-.038*t,stemgreen if not dry else husk,6,I,.042-.038*(j+1)/11)
    for k in [-1,1]:
        tilt=U(.013,.186)
        for j in range(47):
            t=.128+.864*(j+U(0,.659))/47
            if t>split and U(0,1)<.098:continue
            base0=axispoint(t)
            beta=startangle-drop*t
            tangent=axis*cos(beta)+Zup*sin(beta)
            l=(.107+.693*sin((t**.859)*pi)**.69)*U(.848,1.151)*L/4.5
            dim=.0453*U(.681,1.22)*(1-.591*t**4)
            slope=tilt+.293*sin(t*4.275)+U(-.21,.15)
            vein=U(.111,.966)
            tip=U(.426,.748)+.283*t
            droop=U(.511,1.061)+.421*age
            blade=[];uv=[]
            for u in (0,.28,.63,.856,1.):
                lateral=u*l*(1.04-.188*u-.49*t**4)
                center=base0+transverse*k*lateral+tangent*tip*u*l+Zup*(slope*u-droop*u*u*.682)*l
                w=dim*(.974-.984*u**2.9)
                blade.append([center+tangent*w*v+Zup*(.205*v*w-.25*abs(v)*w) for v in (-1.,0.,1.)])
                uv.extend([(u,v,vein) for v in (-1,0,1)])
            mapped(blade,m,uv)
def maketree(variant):
    starttree()
    effective_height=[8.469,7.2,9.72,8.118,7.98][variant]
    bend=[.72,1.723,1.218,3.273,2.584][variant]
    sway=U(-.433,.632)
    def center(t):return V((bend*(1.419*t-.468*t**2)+.05*sin(8*t),sway*sin(3.13*t),t*effective_height))
    rings=[];uv=[]
    cc=U(.83,1.096)
    z=-.241;angle=U(-.08,.07)
    while z<effective_height-.016:
        h=U(.129,.216)
        for p,d in [(0,-.003),(.061,.005),(.163,-.002),(.579,-.003),(.947,-.007)]:
            t=(z+p*h)/effective_height
            r=cc*(.145+.059*exp(-max(t,.0)*9.01)+.104*exp(-max(t,.0)*33)+.021*cos(t*4.1)**5+.063*t**10)+d
            pt=center(t);row=[]
            for j in range(23):
                a=j*tau/22
                rr=r*(1+.043*sin(a*5+t)+.024*cos(a*8-4*t))
                row.append(pt+V((rr*cos(a),rr*sin(a),.0212*cos(a+4*t)+.0097*sin(4*a+t)+angle*sin(a*.0+t))))
                uv.append((j/22+.017*sin(8*t),z*.417+p*h*.417,0))
            rings.append(row)
        z+=h
    mapped(rings,bole,uv)
    # Embossed growth scars on lower portion of the trunk
    for j in range(1,len(rings),5):
        if U(0,1)<.852:
            a=rng.randrange(0,11);b=rng.randrange(a+4,23)
            pipe(rings[j][a:b],U(.0014,.0041),scar,n=4)
    for j in range(22):
        a=j*2.4
        rod(center(.021)+unit(a).to_3d()*.171,center(-.021)+unit(a+.173).to_3d()*U(.268,.416),U(.021,.046),broadbark,6,I,.011)
    head=center(1)
    for j in range(47):
        a=2.4*j
        r=.196+(j/47)*.106
        A=T(*(head+V((r*cos(a),r*sin(a),-.811+j*.022))),a)@R(-.955,'Y')
        box((0,0,0),(.348,.156,.105),husk,A)
    for j in range(17):
        a=2.43*j
        A=T(*(head+V((.392*cos(a),.392*sin(a),U(-.531,-.067)))),a)@R(.275,'Y')
        lathe((0,0,0),[(.002,-.149),(.074,-.115),(.107,-.063),(.129,.024),(.094,.117),(.043,.158),(.008,.174)],kernel if j%5 else husk,10,A)
    for j in range(25):
        t=j/24
        coco_frond(center(1-t*.057),j*2.39996+U(-.16,.16),U(4.296,5.378)*(1-.473*(1-t)**4),1.485-1.368*t+U(-.094,.18),.94+.477*t+U(-.23,.246),t)
    return endtree('Coconut / '+str(variant+1))

def rosette(variant):
    starttree()
    if variant<4:
        count=[15,11,21,18][variant]
        for j in range(count):
            angle=j*2.39759
            r=U(.061,.587)
            p=V((cos(angle)*r*.417,sin(angle)*r*.417,-.124))
            direction=V((cos(angle)*r,sin(angle)*r,U(.821,1.347)-r*.44))
            q=p+direction
            no=U(.51,.89)
            rod(p,q,.012,husk,6,I,.007)
            for i in range(13):
                k=i/12
                pp=q-direction*(.547*k)
                az=angle+i*2.417+U(-.141,.168)
                l=U(.212,.39)*[.886,1.341,.87,1.012][variant]*(1-.343*(1-k)**4)
                w=l*U(.183,.293)
                m=pick([[fresh,fern,lemonleaf],[jadeleaf,fern],[waxyleaf,fern],[fresh,lemonleaf,fern]][variant])
                shoot(pp,az,U(1.093,1.74)-k*1.375,l,w,m,U(.267,.734),U(-.369,.399),7,variant==1,no+.327*(.5-k))
            if variant in [1,2] and j%4==1:
                p=q+V((.0,.0,.089));rod(q,p,.0028,stemgreen,4)
                for n in range(6):
                    k=n*tau/6
                    C=T(*p,k)@R(-.345,'Y')
                    lathe((.013,0,0),[(.001,-.002),(.016,.0),(.002,.002)],petal,6,C,.521)
                cyl(p,.006,.01,pollen,8)
    else:
        for j in range(19):
            a=j*2.4+U(-.373,.327);r=U(.115,.525)
            q=V((r*cos(a),r*sin(a),U(.658,1.516)))
            rod((0,0,-.15),q,.011,husk,6,I,.008)
            for n in range(9):
                shoot(q-V((0,0,.027*n)),a+n*2.56,1.663-.133*n,U(.299,.675),U(.042,.098),plume,U(.641,1.166),U(-.416,.586),8)
    return endtree("Littoral shrub / "+str(variant+1))
def wood_tube(path,radii,material,regularity=.172,n=11):
    # Interconnected tapered branching; bent centreline and a fluted cross-section.
    up=V((0,1,0))
    rows=[]
    for j,(p,r) in enumerate(zip(path,radii)):
        a=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
        side=a.cross(up).normalized();up=side.cross(a).normalized()
        row=[]
        for q in range(n+1):
            b=tau*q/n
            scale0=r*(1+regularity*(.75*cos(5*b-.094*j)+.56*sin(6*b+.119*j)+.335*cos(2*b+.045*j)))
            row.append(p+float(scale0)*(side*cos(b)+up*sin(b)))
        rows.append(row)
    coords=[(q/n,4.2*j/len(path),0) for j in range(len(path)) for q in range(n+1)]
    mapped(rows,material,coords)
def laurel_tree(i):
    starttree()
    L=[6.84,5.712,7.33,6.56][i]
    base=V((0,0,-.19))
    elbow=V((U(-.22,.19),U(-.176,.145),L*U(.221,.32)))
    trunk=spline([base,base.lerp(elbow,.37)+V((-.092,.042,0)),elbow,elbow+V((.058,.04,.172))],4)
    rr=random.Random(4337+i)
    wood_tube(trunk,[.143+.046*(1-j/len(trunk))+.175*exp(-j*1.239) for j in range(len(trunk))],bole,.183,18)
    for j in range(5):
        a=j*2.411
        axis=V((cos(a),sin(a),0))
        root=spline([base+V((0,0,.71)),base+axis*.181+V((0,0,.391)),base+axis*.376+V((0,0,.213)),base+axis*.65],4)
        wood_tube(root,[.102-.078*t for t in np.linspace(0,1,len(root))],broadbark,.246,7)
    for j in range(15):
        a=j*2.396+U(-.237,.238)
        r=(1-j/19)*U(1.73,2.78)
        d=V((r*cos(a),r*sin(a),L*(.596+j*.026)))
        p=elbow.lerp(trunk[5],(15-j)/15)
        f=V((.093*sin(a*3.46),.316*cos(a*3.111),U(-.538,.358)))
        q=p.lerp(d,.491)+f
        sign=V((-sin(a),cos(a),0));vec=V((cos(a),sin(a),0))
        p=elbow.lerp(trunk[8],rr.uniform(-.127,1.336))
        mid=p.lerp(q,.51)+V((.022,-.07,.146))+sign*rr.uniform(-.15,.122)
        point=q.lerp(d,.576)+sign*rr.uniform(-.151,.18)+vec*rr.uniform(-.176,.119)
        limb=spline([p,mid,q,point,d],3)
        wood_tube(limb,[.068*(1-t)**.81+.021 for t in np.linspace(0,1,len(limb))],broadbark,.129,8)
        for k in range(7):
            c=k*2.3997+.61*a
            r=U(.36,.91)
            t=d+V((r*cos(c),r*sin(c),U(-.412,.608)))
            r0=q.lerp(d,U(.33,1))
            rod(r0,t,.024,broadbark,6,I,.014)
            for h in range(4):
                z=t+V((U(-.548,.574),U(-.573,.544),U(-.514,.586)))
                rod(t,z,.008,broadbark,4,I,.004)
                col=pick([jadeleaf,waxyleaf,fresh,fern] if i!=1 else [jadeleaf,waxyleaf,lemonleaf])
                for b in range(6):
                    l=U(.238,.405)
                    shoot(z,b*1.069+a+.704*k,U(.082,1.791),l,l*U(.183,.284),col,U(.343,.686),U(-.282,.274),5,False)
    return endtree("Calophyllum / "+str(i+1))
def screw_pine(i):
    starttree()
    count=[83,58,71][i]
    for j in range(count):
        a=j*2.401;h=j/(count-1)
        length=(.467+.596*sin(h*pi*.853))*U(.714,1.10)
        w=U(.018,.039)
        p=V((U(-.132,.133),U(-.124,.121),-.083))
        shoot(p,a,U(1.321,1.778)-h*.373,length,w,streak if j%7 else paleleaf,.377+h*.833,U(-.344,.442),8,False)
    return endtree("Screw pine / "+str(i+1))
def linked(obj0,title,mat):
    o=obj(title,obj0.data)
    o.matrix_world=mat
    return o
def species():
    palms=[maketree(i) for i in range(5)]
    bushes=[rosette(i) for i in range(5)]
    grasses=[screw_pine(i) for i in range(3)]
    trees=[laurel_tree(i) for i in range(4)]
    return palms,bushes,grasses,trees
palettes=species()
palmtree,lettuce,pine,laurel=palettes
def transplant():
    keep=[]
    for collection in [oldgroup("14"),oldgroup("15")]:
        for o in list(collection.objects):
            key=o.name.split('.')[0]
            if key not in ['Scaevola','Cocos nucifera','Pandanus','Calophyllum']:continue
            v=o.matrix_world.translation
            x,y,_=P.inverted()@v
            p=N.inverted()@v
            u,w,_=K.inverted()@v
            # Move the plants that border the footpath with the adjusted route.
            a0=V((p.x,p.y))
            key0=min(range(len(former_spine)),key=lambda j:(a0-former_spine[j]).length_squared)
            if (former_spine[key0]-a0).length<5.94:
                offset=spine[key0]-former_spine[key0]
                p+=V((*offset,0))
                o.location=N@V((p.x,p.y,level(p)-.057))
            d=level(p,trail_d)
            if not free_garden(p) or (d<1.544 and key!="Pandanus"):rm(o);continue
            if -16.26<u<14.374 and -6.5<w<26.74:rm(o);continue
            if 21.85<x<25.43 and -7.83<y<7.45:rm(o);continue
            if key=='Cocos nucifera':
                t=pick(palmtree[:3] if d<3.3 else palmtree)
                o.data=t.data
            if key=='Pandanus':
                o.data=pick(pine).data
                if d<1.65:o.scale*=.74
            if key=="Scaevola":
                o.data=pick(lettuce[:4] if U(0,1)>.046 else lettuce[-1:]).data
                if d<2.19:o.scale*=.86
            if key=='Calophyllum':o.data=pick(laurel).data
            keep.append(o)
    return keep
def free_garden(pt,ignore=False):
    p=N@V((pt[0],pt[1],1.81))
    x,y,z=P.inverted()@p
    if -23.53<x<22.65 and -9.246<y<30.592:return False
    if 21.281<x<26.936 and -7.25<y<6.04:return False
    # Keep the Pearl jetty and the attached stair clear.
    if -27.34<x<-22.55 and y>11.26:return False
    if ((pt[0]-spine[0][0])**2+(pt[1]-spine[0][1])**2)<11.32:return False
    return True
def grow(templates,pt,scale,angle=None,ns='Fringe'):
    p=V(pt[:2]);z=level(p)
    if z<.561 or not free_garden(p):return
    t=pick(templates)
    mm=N@T(*p,z-.026,angle if angle is not None else U(0,tau))@Matrix.Scale(scale,4)
    return linked(t,ns+" / "+t.name.split('/')[0].strip(),mm)
def garden():
    original=transplant()
    def plot(xx,yy,scale,choices,groupname='Dune'):
        p=xy(xx,yy)
        if level(p,trail_d)>2.071:grow(choices,p,scale,ns=groupname)
    # Palms distributed along the shallow berm, preserving the main ocean views.
    for u,v in [(349,247),(334,240),(301,307),(306,295),(301,317),(312,319),(346,321),(348,326),(355,337),(427,339),(421,351),(658,332),(705,273),(734,241),(752,203),(719,248),(747,231),(716,213)]:
        p=V(xy(u,v))
        if level(p,trail_d)>2.021:
            grow(palmtree,p,U(.823,1.248))
            for j in range(rng.randint(3,9)):
                q=p+unit(j*2.39)*U(.491,2.481)
                if level(q,trail_d)>1.999:grow(pick([pine,lettuce[:3]]),q,U(.424,.831))
    # Canopy at the beach. The two western palms are visible from Hawker.
    def kt(x,y):
        return V((N.inverted()@K@V((x,y,0)))[:2])
    for x,y,k,rot,scale in [(11.491,6.294,2,.887,.948),(14.628,7.147,3,.038,1.126),(-12.721,14.92,1,.923,1.02),(-11.562,17.415,4,1.244,1.14),(-7.391,17.816,1,-1.57,.951)]:
        p=kt(x,y)
        grow([palmtree[k]],p,scale,rot)
        for j in range(13):
            q=p+unit(2.39*j)*U(.311,2.392)
            if level(q,trail_d)>1.914:grow(lettuce[:4] if j%3 else pine,q,U(.417,.778))
    for j in range(34):
        grow(lettuce[:4] if j%3 else pine,kt(U(10.885,12.975),U(-4.719,6.433)),U(.552,1.048))
    # Thicker terrestrial tree belt between beach pools and at the service court.
    # Keep the same lanes; clip plants around entries and skirting paths.
    for line0 in [spine[8:101],upper[3:-4]]:
        for ix,p in enumerate(line0[:-1]):
            t=(line0[ix+1]-p).normalized()
            n=V((-t.y,t.x))
            for sign in [-1,1]:
                if U(0,1)<.67:
                    q=p+n*sign*U(2.655,3.881)
                    if level(q,trail_d)<2.519:continue
                    grow(lettuce[:4],q,U(.737,1.42),ns='Alley')
    for i in range(29):
        t=spine[6+i*3];q=spine[7+i*3]
        d=(q-t).normalized()
        n=V((-d.y,d.x))
        for r in [-1,1]:
            p=t+n*r*U(3.137,4.11)
            if level(p,trail_d)>2.534:grow(laurel if i%3 else palmtree,p,U(.884,1.371),ns='Canopy')
    for line in [[(366,218),(396,198),(462,208),(536,218),(615,201),(694,178),(742,167)],[(434,345),(511,347),(588,346),(661,329),(697,294),(725,257)]]:
        lp=spline(route(line),7)
        for j,p in enumerate(lp):
            q=p+unit(U(0,tau))*U(.5,1.985)
            if level(q,trail_d)>2.52:grow(palmtree if j%3 else laurel,q,U(.864,1.314),ns='Beach garden')
    # Field and central service rooms are separated by thickets.
    for u0,v0,rx,ry,n in [(373,232,8,14,25),(410,217,34,7,26),(721,212,16,12,27),(716,238,8,15,32),(449,264,14,15,24),(429,301,7,13,16),(433,335,3,19,17),(350,244,15,7,26),(675,287,14,12,31)]:
        for j in range(n):
            u=u0+U(-rx,rx);v=v0+U(-ry,ry)
            plot(u,v,U(.843,1.25),pick([laurel,palmtree]) if j%3 else lettuce[:3],'Tree belt')
    for templates in palettes:
        for m in templates:rm(m)
garden()
rng.setstate(garden_random_state)

