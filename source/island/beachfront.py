"""The beach by the lunch counter. Beach orientation and foreground anchors."""
daily_seed=rng.getstate()
rng.seed(1319684)
group("Hawker  /  Outdoor tables and shade")
islandteal=spun("Seafoam / sun pillows","57bdb7","a0e7dc",123,.693)
darkmesh=spun("Sling • charcoal","201c1c","493f38",177,.612)
shorewhite=spun("Beach umbrella / ivory","ded6c1","fffaf3",107,.676)
def scape(B,x,y):
    v=N.inverted()@B@V((x,y,0))
    return level(v)-B.translation.z
def atgrade(B,x,y,a=0,lower=.0):
    return B@T(x,y,scape(B,x,y)-lower,a)
def brush_in(X,mesh,scale,title=None):
    me=bpy.data.meshes[mesh]
    o=obj(title or mesh,me)
    o.matrix_world=X@Matrix.Scale(scale,4)
    return o
def clean_rectangle(B,rect,types=("Coconut /","Screw pine /","Littoral shrub /","Calophyllum /")):
    x0,x1,y0,y1=rect
    inv=B.inverted()
    bpy.context.view_layer.update()
    for o in list(s.objects):
        if o.type!="MESH" or not o.data.name.startswith(types):continue
        p=inv@o.matrix_world.translation
        if x0<p.x<x1 and y0<p.y<y1:rm(o)
def beachchair(C):
    for side in (-1,1):
        x=side*.34
        rod((x,-.421,.013),(x,-.549,.391),.026,walnut,8,C)
        rod((x,.846,.013),(x,.756,.383),.025,walnut,9,C)
        box((x,.265,.346),(.046,1.674,.091),ebony,C)
        beam((x,-.292,.387),(x,-.823,1.017),.043,.048,walnut,C)
        beam((x,-.521,.353),(x,-.647,.76),.023,.021,woodseat,C)
    fillet(C,(0,.414,.395),(.695,1.439,.084),.026,darkmesh)
    ring((0,.414,.398),.695,1.439,.027,0,.0028,sisal,C)
    fillet(C@T(0,-.28,.449)@R(-.856),(0,-.409,0),(.699,.819,.079),.035,darkmesh)
def bean(C,k):
    rows=[]
    for t in np.linspace(-1.559,1.564,34):
        r=abs(cos(t))**.736
        row=[]
        for theta in np.arange(51)*tau/51:
            wob=.04*sin(theta*4+k+t*3)+.0097*sin(theta*23+t*3-k)-.024*sin(theta*7+1.488*t)
            u=(.619+wob)*r*cos(theta);v=(.757+wob)*r*sin(theta)
            h=.346+copysign(.319*abs(sin(t))**.73,t)
            h-=.285*exp(-3.91*(u*u+v*v))*(t>0)*ss(0.,1.13,t)
            h+=.122*max(.0,-v+.022)*ss(-.2,.21,t)
            row.append(C@V((u,v,h)))
        rows.append(row)
    grid(rows,islandteal,True,True)
    for j in (11,21):pipe(rows[j],.0041,linen,n=5,loop=True)
def beach_setup():
    clean_rectangle(K,(5.196,27.05,6.72,31.431))
    clean_rectangle(K,(9.26,23.395,-11.471,6.72))
    # Slender trunks straddling the line of sight to the table.
    for i,(x,y,angle,r) in enumerate([(13.993,15.88,-2.754,1.32),(8.809,19.645,2.77,1.345),(17.71,11.794,.233,1.25),(7.177,12.933,2.047,1.204)]):
        brush_in(atgrade(K,x,y,angle,.058),("Coconut / 1","Coconut / 2","Coconut / 3","Coconut / 2")[i],r,'Hawker / High palm')
    start(K)
    awning(T(11.804,17.95,scape(K,11.804,17.95)-.033,.15)@Matrix.Scale(1.077,4),1.58)
    finish("Hawker / White parasol • two chairs by the palm")
    start(K)
    for i,x in enumerate([1.078,5.736,9.934,13.824,18.794]):
        y=22.443+U(-.261,.325)
        z=scape(K,x,y)
        if z<-1.55:continue
        awning(T(x,y,z-.042,U(-.437,.592))@Matrix.Scale(.989,4),1.677)
        for k in [-1,1]:
            xx=x+.731*k
            beachchair(T(xx,y+.421,scape(K,xx,y+.421)-.051,.108*k))
        for u in [x-1.823,x+1.564]:
            yy=y+1.613
            E0=T(u,yy,scape(K,u,yy)-.081,U(-.84,.55))
            bean(E0,i)
    finish("Hawker / Row of sun loungers and seafoam pillows")
beach_setup()
def welcome_sign():
    # At this (west) gable the counter recedes to the right of the timber screen.
    start(K)
    for rad,phi in [(.631,.25),(.559,.512)]:
        pipe([(8.866,-3.056+rad*cos(t),1.86+rad*sin(t)) for t in np.linspace(phi,2*pi-phi,91)],.017,dryplaster)
    finish("Hawker / White open circles")
    serif('HAWKER',K@T(8.876,-3.026,1.86,pi*.5)@R(pi/2),.234,slab,'Hawker / Sand path sign')
    for i in range(18):
        x=U(9.146,10.162);y=U(-5.746,-.01)
        mesh=pick(["Littoral shrub / 2","Screw pine / 2","Littoral shrub / 5","Littoral shrub / 3"])
        brush_in(atgrade(K,x,y,U(0,tau),.035),mesh,U(.563,.85))
    for i in range(32):
        x=U(10.69,15.946);y=U(.764,4.194)
        if 11.846<x<14.456 and y<2.817:continue
        brush_in(atgrade(K,x,y,U(0,tau),.04),pick(["Screw pine / 1","Littoral shrub / 1","Screw pine / 2"]),U(.69,1.274))
    for i in range(13):
        brush_in(atgrade(K,U(-10.713,-9.012),U(-5.964,-1.823),U(0,tau),.055),pick(["Screw pine / 3","Littoral shrub / 2","Littoral shrub / 3"]),U(.58,.986))
    still("68 Hawker from the path",K,(18.737,6.632,1.342),(8.737,4.771,1.342),36.52,(-.339,.015))
    ratios['68']=959/630
    still("69 The blue chair",K,(7.317,13.864,1.032),(11.488,17.791,.724),34,(0,-.045),(5.238,6.3))
    still("70 The long lunch",K,(-10.92,7.971,1.32),(-2.225,5.658,1.152),29,(0,-.056))
welcome_sign()
def almond():
    starttree(K)
    # Low branch framing the beachfront counter. Curved trunk emerges behind the viewer.
    p=V((-6.725,13.599,scape(K,-6.725,13.599)-.143))
    b=V((-6.776,13.305,1.622))
    stem=spline([p,V((-6.803,13.646,.655)),b,V((-6.59,13.37,2.661)),V((-6.37,13.76,3.257))],7)
    wood_tube(stem,[.092+(1-t)*.072 for t in np.linspace(0,1,len(stem))],broadbark,.153,11)
    for j in range(9):
        d=V((cos(j*2.4),sin(j*2.4),.2))
        root=stem[11+int(j*1.28)]
        mid=root+d*U(.64,1.177)+V((0,0,.539))
        end=mid+d*U(.991,1.758)+V((0,0,U(-.288,.47)))
        if j==0:
            mid=V((-6.539,11.753,2.421));end=V((-6.897,10.509,2.011))
        curve=spline([root,mid,end],9)
        wood_tube(curve,[.051*(1-t)+.018 for t in np.linspace(0,1,len(curve))],broadbark,.09,7)
        for i in range(7):
            start0=curve[rng.randrange(7,18)]
            q=start0+V((U(-.651,.726),U(-.761,.564),U(-.216,.651)))
            rod(start0,q,.012,broadbark,6,I,.006)
            for k in range(7):
                t=q+V((U(-.394,.426),U(-.437,.467),U(-.301,.478)))
                rod(q,t,.0047,stemgreen,5,I,.002)
                for l in range(5):
                    shoot(t,k*.51+l*1.256,U(-.193,1.112),U(.169,.264),U(.053,.11),pick([fresh,waxyleaf,fern,lemonleaf]),U(.223,.66),U(-.61,.524))
    # Pendant terminal twigs and sunstruck leaves above the edge of the canopy
    curve=spline([stem[18],V((-7.17,12.411,2.718)),V((-7.91,11.153,2.119)),V((-8.652,10.973,1.825))],8)
    wood_tube(curve,[.043*(1-t)+.0041 for t in np.linspace(0,1,len(curve))],broadbark,.08,8)
    for j in (13,16,18,20,23,24):
        p0=curve[j];end=p0+V((U(-.18,.14),U(-.17,.096),U(-.123,.118)))
        rod(p0,end,.007,stemgreen,8,I,.0036)
        for i in range(5):
            shoot(end,.72*i+U(-.31,.36),U(-.377,.717),U(.102,.202),U(.047,.089),pick([fresh,fresh,fern,lemonleaf]),U(.269,.696),U(-.611,.639))
    # A single low limb above the sand tables, separate from the roof.
    limb=spline([stem[19],V((-6.79,11.847,2.611)),V((-6.211,10.606,2.348)),V((-6.336,10.111,2.037)),V((-6.174,9.971,2.061))],6)
    wood_tube(limb,[.028*(1.-t)+.0052 for t in np.linspace(0.,1.,len(limb))],broadbark,.083,9)
    for i in (11,13,14,17,19,21,22,24):
        p0=limb[i]
        tip=p0+V((U(-.26,.182),U(-.29,.06),U(-.128,.062)))
        rod(p0,tip,.00614,stemgreen,6,I,.0032)
        for a in np.linspace(.0,tau,5,endpoint=False):
            shoot(tip,a+U(-.36,.36),U(-.188,.792),U(.137,.208),U(.051,.089),pick([fresh,fern,lemonleaf]),U(.221,.661),U(-.51,.663))
    endtree("Hawker / Terminalia branch")
almond()
rng.setstate(daily_seed)
