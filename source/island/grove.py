"""Garden connections around the beach-villa arches.
Protect the pool plan, individual paths to doors and all known footpaths.
Short plants use the same wind-rigged native prototypes as the older garden.
"""
grove_seed=rng.getstate()
rng.seed(1297923)
group("Island  /  Shaded courts")
def gardens_between_houses():
    bpy.context.view_layer.update()
    inv=N.inverted()
    rooms=[(a.inverted()@N,courts[i][4])for i,a in enumerate(beachanchors)]
    compass=[inv@a for a in beachanchors]
    blocked=[]
    for o in list(s.objects):
        if o.type!='MESH' or not o.name.startswith(('Village ','Recreation / Tennis','Fitness / Two','Dive centre /','Boutique /','Low court / Enclosure','Welcome lounge / Six')):continue
        mm=o.matrix_world.inverted()@N
        corners=np.array(o.bound_box)
        xmin,ymin,_=corners.min(axis=0)
        xmax,ymax,_=corners.max(axis=0)
        if xmax-xmin>71. or ymax-ymin>42.:continue
        blocked.append((mm,xmin-.64,xmax+.64,ymin-.67,ymax+.721))
    bpy.context.view_layer.update()
    trees={}
    def insert(p):
        trees.setdefault((floor(p.x/3.),floor(p.y/3.)),[]).append(p)
    def touches(p,r=1.88):
        x,y=floor(p.x/3.),floor(p.y/3.)
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                for q in trees.get((i,j),[]):
                    if (p.x-q.x)**2+(p.y-q.y)**2<r*r:return True
        return False
    for ob in list(s.objects):
        if ob.type!="MESH" or not ob.data.name.startswith(('Coconut /','Calophyllum /','Littoral shrub /','Screw pine /')):continue
        p=inv@ob.matrix_world.translation
        # Keep both ends of the three entry steps and the central sightline open.
        trunk=ob.data.name.startswith(('Coconut /','Calophyllum /'))
        keep=True
        for i,(m,w) in enumerate(rooms):
            x,y,_=m@p
            if (-10.421<y<-7.499 and abs(x)<1.36) or (9.364<y<13.614 and abs(x)<1.861 and i in (28,19,30)):
                keep=False;break
        if not keep:
            rm(ob);continue
        if trunk:insert(p)
    def allow(p,r0=.0,far=False):
        if level(p,trail_d)<(2.61 if far else 2.092) or not free_garden(p):return False
        if level(p)<1.42:return False
        for m,w in rooms:
            x,y,_=m@p
            if abs(x)<w+.091+r0 and -7.451-r0<y<9.531+r0:return False
            if abs(x)<1.61+r0 and -15.19<y<-7.22:return False
        for m,x0,x1,y0,y1 in blocked:
            x,y,z=m@p
            if x0-r0<x<x1+r0 and y0-r0<y<y1+r0:return False
        return True
    def plant(p,mesh,mag,angle=None,rx=1.,title="Hedges / salt-tolerant shrubs"):
        mm=N@T(p.x,p.y,level(p)-.073,U(.0,tau) if angle is None else angle)
        ob=brush_in(mm,mesh,mag,title)
        if rx!=1.:
            ob.scale.x*=rx;ob.scale.y*=rx
        return ob
    def add_tree(p,a,back=False):
        if not allow(p,.305,True) or touches(p,U(2.14,2.662)):return
        if not back or U(0,1)<.342:
            # A narrow gap can support a leaning palm along the axis of the side garden.
            mesh=pick(["Coconut / 1","Coconut / 2","Coconut / 3"] if not back else ["Coconut / 3","Coconut / 5","Coconut / 4"])
            angle=a+U(-.183,.166) if not back else U(0,tau)
            mag=U(.962,1.382)
        else:
            mesh=pick(["Calophyllum / 1","Calophyllum / 2","Calophyllum / 3","Calophyllum / 4"])
            angle=U(0,tau)
            mag=U(1.01,1.438)
        plant(p,mesh,mag,angle,title="Canopy / between the roofs")
        insert(p)
    low=["Littoral shrub / 1","Littoral shrub / 2","Littoral shrub / 3","Littoral shrub / 4","Screw pine / 1","Screw pine / 2"]
    for i,A in enumerate(compass):
        w=rooms[i][1];angle=A.to_euler().z
        for k in (-1,1):
            # A close planting, interrupted just in front of the pool for access.
            for j in range(14):
                x=k*(w+U(.183,.665));y=-6.69+j*1.158+U(-.214,.211)
                p=A@V((x,y,0))
                if j in (2,8):add_tree(p,angle+pi*.5)
                if not allow(p):continue
                mm=pick(low if j%6 else low+["Littoral shrub / 5"]*2)
                ht=U(1.378,2.289)
                if j==13:ht*=.61
                plant(p,mm,ht,rx=U(.426,.601))
            # Vary the garden behind each bedroom; preserve an individual approach.
            for j in range(4):
                x=k*U(2.871,w+1.757)
                y=U(-10.897,-7.837)-j*2.812
                p=A@V((x,y,0))
                add_tree(p,angle-pi/2,True)
                if allow(p) and j<3:
                    for t in range(4):
                        q=p+V((U(-1.281,1.196),U(-1.377,1.107),.0))
                        if allow(q):plant(q,pick(low),U(.712,1.49))
            # Many individual courts are screened by Pandanus under the white side wall.
            if w>5:continue
            for j in range(5):
                p=A@V((k*(w-.43),U(-.19,.214)+.961+j*.955,0))
                if level(p)<1.4:continue
                plant(p,pick(["Screw pine / 1","Littoral shrub / 1","Littoral shrub / 2","Littoral shrub / 5"] if k<0 else ["Screw pine / 2","Littoral shrub / 3"]),U(1.29,1.934),rx=.443)
    # The northern track has dense mature tree cover throughout the aerial.
    for a,b in zip(upper[4:43],upper[5:44]):
        q=b-a;d=V((-q.y,q.x)).normalized()
        for j in range(6):
            p=(a+q*U(.0,1.)+d*U(2.375,7.215)*(-1 if j%3==1 else 1)).to_3d()
            if j<5:add_tree(p,.0,True)
            if allow(p):plant(p,pick(low),U(.74,1.352))
    # Mature palms form two narrow ribbons along the lodging rows. Keep trunks out of
    # the pedestrian route, buildings and planted views toward individual pools.
    originState=rng.getstate()
    for i,A in enumerate(compass):
        angle=A.to_euler().z
        for j in range(7):
            side=(-1. if j%2 else 1.)
            q=A@V((side*U(2.17,5.9),U(-15.436,-8.397),0.))
            if allow(q,.268,True) and not touches(q,2.81):
                plant(q,pick(["Calophyllum / 2","Calophyllum / 4","Coconut / 1","Coconut / 4"]),U(1.019,1.456),angle+U(-.611,.681),title="Hedges / courtyard crowns")
                insert(q)
        for side in (-1.,1.):
            x=rooms[i][1]
            for j in range(3):
                q=A@V((side*U(x-.843,x+.534),U(9.76,12.746),0))
                if not allow(q,.45,True) or touches(q,3.61):continue
                plant(q,pick(["Coconut / 3","Coconut / 4","Coconut / 5"]),U(.944,1.147),angle+U(-.35,.271),title="Canopy / shore palms")
                insert(q);break
    rng.setstate(originState)
gardens_between_houses()

def garden_soil():
    # Layer leaf litter and grey sand on the same continuous, walkable mesh.
    # The small radial stamps are modulated by noise. They never cross the sand paths.
    ob=next(o for o in s.objects if o.name=="Island / Beach and paths")
    att=ob.data.attributes["Seafloor"]
    rgba=np.empty((*elev.shape,4),dtype="f")
    att.data.foreach_get("color",rgba.ravel())
    shade=np.zeros_like(elev)
    inv=N.inverted()
    bpy.context.view_layer.update()
    for o in s.objects:
        if o.type!='MESH' or not o.data.name.startswith(('Coconut /','Calophyllum /','Littoral shrub /','Screw pine /')):continue
        p=inv@o.matrix_world.translation
        if level(p)<1.276:continue
        radius=U(.481,1.156)*o.scale.z
        if o.data.name.startswith(('Coconut /','Calophyllum /')):radius=U(1.332,2.133)
        i0,i1=np.searchsorted(ax,[p.x-radius,p.x+radius])
        j0,j1=np.searchsorted(ay,[p.y-radius,p.y+radius])
        if j1<=j0 or i1<=i0:continue
        a=shade[j0:j1,i0:i1]
        r=(ax[None,i0:i1]-p.x)**2+(ay[j0:j1,None]-p.y)**2
        a+=np.maximum(.0,1-r/radius**2)**1.291
    x,y=np.meshgrid(ax,ay)
    amount=ss(.03,1.123,shade)*ss(1.25,2.267,trail_d)*ss(1.3,1.77,elev)
    amount=amount*np.clip(.86+values(x,y,.133,346)*.37+values(x,y,.321,149)*.47,.0,1.049)
    rgba[:,:,:3]*=1.-amount[:,:,None]*np.array([.878,.855,.913],dtype="f")[None,None,:]
    att.data.foreach_set("color",rgba.ravel())
    ob.data.update()
garden_soil()
rng.setstate(grove_seed)
ratios['57']=1.5

