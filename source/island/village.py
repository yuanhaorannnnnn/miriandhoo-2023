"""Landward buildings and canopy. Massing follows the centre of the aerial, not parcel boundaries."""
remove('11')
remove('12')
village_seed=rng.getstate()
rng.seed(170115)
group("Island  /  Village, court and landings")
cinder=mat("Concrete / bleached mineral","b1a697",.775,0,"ebdfce",(8,7,6),.011)
servicewall=mat("Porcelain white","ccc9c1",.659,0,"f1eee8",(33,32,12),.0011)
serviceglass=mat('Tinted screen',"192527",.21,.495,"455453",(9,6,.875),.00037)
zincroof=mat("Weathered grey roof","5b6463",.651,.442,"adb1a4",(2,3,9),.0062)
cement=mat("Store / shaded wall","a29581",.61,0,"d3c6aa",(7,9,16),.00388)
nearlyblack=mat("Warm charcoal wood","241916",.461,.055,"4c3934",(7,11,2),.00112)
slateblue=mat("Marine equipment","295264",.493,.161)
lawn=mat("Plaza / salt lawn","374715",.7,0,"57802a",(31,41,32),.0089)
hardware=mat("Window louvre","5b5552",.367,.612)
nets=mat("Fence / coated mesh","15332b",.524)
courtblue=mat("Hard court blue","1b4673",.661,0,"405b8b",(16,22,33),.00116)
courtgreen=mat("Court perimeter","2c4b3c",.734)
def solar():
    m=mat("Solar / silver lines","1a243a",.219,.228)
    tc=node("TexCoord",-948,0)
    sep=node("SeparateXYZ",-717,0);link(tc,sep,0,'Object')
    vals=[]
    for i in [0,1]:
        mul=comp('MULTIPLY',(sep,i),5.86,-497,178-218*i)
        val=comp('FRACT',mul,None,-312,169-222*i)
        vals.append(comp('LESS_THAN',val,.021,-137,158-225*i))
    top=comp('MAXIMUM',vals[0],vals[1],75,116)
    mapcurve(top,bs,0,[(0.,'10192c'),(.96,'6d747d')],264,201)
    return m
solarcell=solar()
def site_at(x,y,z=1.801,a=.151):
    return loc(33.75+(790+x*972/956)*1012.5/2406,33.75+(232+y*972/956)*1012.5/2406,z,a)
def services():
    # Metres in the roof plane. Seven larger modules, utility rooms and plant.
    plan=[(211,365,34.9,10.61,.152,4.53,0),(329,321,23.2,9.85,.154,4.603,1),
        (325,389,25.8,10.31,.151,5.1,2),(432,301,35.1,8.157,.164,5.32,2),
        (535,282,32.922,8.43,.171,5.248,2),(417,343,26.91,9.147,.162,4.88,3),
        (519,324,31.97,9.201,.161,4.776,2),(443,377,33.748,8.611,.14,5.46,2),
        (546,358,33.223,8.632,.17,5.327,2),(626,273,10.566,8.657,.157,4.512,1),
        (673,270,16.37,12.24,.172,4.495,3),(641,324,14.1,9.56,.158,3.886,0),
        (683,326,12.292,9.673,.154,4.333,1),(240,328,13.431,6.941,.154,3.167,3)]
    for idx,(x,y,w,d,a,h,kind) in enumerate(plan):
        B=site_at(x,y,1.794,a)
        # Clear accidental trunks through the roofs without suppressing the bordering hedges.
        clean_rectangle(B,(-w/2-.315,w/2+.315,-d/2-.554,d/2+.554))
        start(B)
        box((0,0,.087),(w+.414,d+.422,.201),cement)
        box((0,0,h/2),(w,d,h),servicewall if kind!=1 else cinder)
        for k in [-1,1]:
            y0=k*(d/2+.071)
            box((0,y0,.36),(w,.11,.374),cement)
            box((0,y0,h-.158),(w+.138,.389,.227),cinder)
            n=max(2,int(w/3.49))
            for i in range(n):
                xx=(i+.5)*w/n-w/2
                if i%6==1 and kind<2:
                    box((xx,y0,1.479),(1.788,.136,2.719),nearlyblack)
                    box((xx,y0+k*.074,1.524),(1.611,.05,2.533),teakcut)
                    box((xx+.674,y0+k*.114,1.246),(.045,.059,.406),steel)
                else:
                    box((xx,y0,1.998),(2.471,.087,1.479),hardware)
                    for j in (-1,1):
                        box((xx+j*.586,y0+.056*k,1.986),(1.115,.046,1.317),serviceglass)
                    box((xx,y0+.082*k,1.333),(2.421,.164,.086),cinder)
                    box((xx,y0+.162*k,2.894),(2.757,.543,.082),zincroof)
                box((xx-1.392,y0,2.365),(.121,.182,4.433),servicewall)
                if h>4.6:box((xx,y0+.041*k,3.58),(2.245,.057,.557),serviceglass)
            for l in (-1,1):
                x0=l*(w/2-.33)
                cyl((x0,y0,h*.496),.053,h-.151,hardware,8)
                cyl((x0,y0,1.29),.077,.143,steel,8)
        if kind==1:
            for k in [-1,1]:
                box((0,0,0),(w+.66,d*.521,.127),cinder,T(0,k*d*.25,h+.384)@R(-k*.169))
            box((0,0,h+.832),(w+.71,.238,.142),slab)
        else:
            box((0,0,h),(w+.431,d+.341,.26),zincroof if kind else nearlyblack)
            for k in (-1,1):
                box((k*w/2,0,h+.25),(.158,d+.135,.394),cinder)
                box((0,k*d/2,h+.254),(w+.179,.171,.393),cinder)
        finish("Village %02d / Enclosure and roof"%(idx+1))
        if kind in (2,3):
            start(B)
            if kind==2:
                for x0 in np.arange(-w/2+1.512,w/2-1.,2.149):
                    for y0 in [-d*.31,d*.316]:
                        C=T(x0,y0,h+.476)@R(.141)
                        box((0,0,0),(2.084,1.448,.11),steel,C)
                        box((0,0,.058),(2.02,1.383,.042),solarcell,C)
                        for sign in (-1,1):box((.29,.53*sign,-.229),(.142,.073,.428),hardware,C)
            for x0 in np.linspace(-w/2+2.091,w/2-2.,max(1,int(w/5.21))):
                y0=U(-.167,.226)
                box((x0,y0,h+.442),(1.72,.892,.536),hardware)
                for k in [-1,1]:
                    xx=x0+k*.411
                    cyl((xx,y0,h+.753),.327,.119,nearlyblack,14)
                    cyl((xx,y0,h+.828),.153,.064,zinc,12)
                    for j in range(7):box((xx-.216+.073*j,y0,h+.84),(.014,.493,.018),steel)
            for y0 in [-.564,.559]:box((0,y0,h+.255),(w-.49,.113,.126),zincroof)
            finish("Village %02d / Plant deck"%(idx+1))
    start(site_at(202,309))
    for j in [-1,1]:
        cyl((3.367*j,0,1.663),2.545,3.373,cinder,35)
        cyl((3.367*j,0,3.411),2.614,.215,slab,35)
        cyl((3.367*j,0,3.561),.516,.15,steel,20)
    box((0,6.5,1.607),(10.778,4.551,3.277),slab)
    box((0,6.5,3.336),(11.032,4.808,.204),cinder)
    finish("Village 15–16 / Water service")
    # A planted screen between staff structures and guest lane
    for j,p in enumerate(spine[8:79]):
        d=(spine[9+j]-p).normalized()
        n=V((d.y,-d.x))
        q=p+n*U(2.14,2.78)
        brush0=pick(["Littoral shrub / 1","Littoral shrub / 2","Littoral shrub / 3"])
        mm=bpy.data.meshes[brush0]
        o=obj("Screen / Seagrape",mm)
        o.matrix_world=N@T(*q,level(q)-.046,U(0,tau))@Matrix.Scale(U(1.,1.497),4)
def palm_court():
    B=site_at(727,273,1.823,.126)
    clean_rectangle(B,(-8.499,8.499,-16.8,16.8))
    start(B)
    box((0,0,.017),(16.664,32.688,.087),courtgreen)
    box((0,0,.069),(12.633,25.716,.021),courtblue)
    for sign in (-1,1):
        for x in [4.115,5.49]:
            box((sign*x,0,.083),(.051,23.771,.012),enamel)
        for y,l in [(11.886,10.989),(6.404,8.248)]:
            box((0,sign*y,.087),(l,.064,.014),enamel)
        for i in np.linspace(-16.188,16.188,11):
            cyl((sign*8.182,i,1.828),.042,3.664,nets,8)
        for h in np.arange(.246,3.613,.149):
            box((sign*8.181,0,h),(.009,32.41,.008),nets)
        for i in np.arange(-16,16,.164):
            box((sign*8.181,i,1.91),(.009,.008,3.411),nets)
        for i in np.linspace(-8.091,8.091,7):cyl((i,sign*16.207,1.836),.042,3.66,nets,8)
        for h in np.arange(.246,3.6,.149):box((0,sign*16.207,h),(16.371,.009,.008),nets)
        for x in np.arange(-8.,8.1,.184):box((x,sign*16.207,1.86),(.008,.009,3.549),nets)
        cyl((sign*6.405,0,.587),.055,1.183,nets,12)
        for j in (-1,1):
            cyl((sign*8.024,j*10.65,3.947),.093,7.763,hardware,9)
            box((sign*8.024,j*10.65,7.867),(1.039,.537,.143),servicewall)
    box((0,0,.084),(.061,12.842,.013),enamel)
    for i in np.linspace(.098,1.03,15):box((0,.0,i),(12.83,.008,.007),nets)
    for x in np.arange(-6.381,6.38,.074):box((x,0,.553),(.006,.007,.919),nets)
    box((0,0,1.075),(12.79,.018,.084),enamel)
    finish("Recreation / Tennis and mesh enclosure")
def shophouse(label,B,w,d,h):
    clean_rectangle(B,(-.52*w,.52*w,-d*.539,d*.534))
    start(B)
    for i in range(3):box((0,d*.291,.071+i*.158),(w+1.225-i*.461,.827*d-.491*i,.192),cinder)
    box((0,0,.326),(w,d,.489),deckwood[1])
    box((0,-d*.131,h*.514),(w*.841,d*.666,h-.092),servicewall)
    box((0,d*.213,h*.541),(w*.814,.068,h*.736),serviceglass)
    for i in np.linspace(-w*.455,w*.455,6):
        for j in [d*.241,d*.457,-d*.465]:
            box((i,j,h*.502),(.144,.172,h),woodseat)
            box((i,j,.681),(.17,.198,.23),walnut)
        box((i,0,h),(.167,d+1.263,.138),maple)
    for i in np.arange(-w*.4,w*.403,1.078):
        box((i,d*.222,h*.535),(.091,.138,h*.778),oaklight)
    for i in np.arange(-w*.43,w*.431,.124):
        if abs(i)>w*.24:box((i,d*.239,h*.541),(.064,.107,h*.824),teakcut)
    for sign in (-1,1):
        box((sign*w*.406,0,h*.614),(.092,d*.653,h*.776),teakcut)
        box((0,sign*d*.464,h-.116),(w+.941,.196,.24),walnut)
        box((0,0,0),(w+1.96,d*.57,.206),oldmat("Shingles •"),T(0,sign*d*.275,h+.299)@R(-.11*sign))
    finish(label+" / Verandah & hip roof",.0043)
    return B
def gym():
    B=site_at(782,254,1.837,.126)
    clean_rectangle(B,(-7.53,7.53,-13.079,13.079))
    start(B)
    for z in [.14,3.342,6.618]:
        fillet(I,(0,0,z),(14.571,24.417,.318),.144,slab)
        for sign in [-1,1]:
            if z>.6:
                for y in np.arange(-12.083,12.084,.108):box((7.252*sign,y,z+.155),(.088,.08,.773),teakcut)
                for x in np.arange(-7.157,7.169,.109):box((x,12.17*sign,z+.155),(.079,.103,.773),teakcut)
    for x in [-6.922,-2.141,2.127,6.922]:
        for y in np.linspace(-11.775,11.775,7):
            cyl((x,y,3.24),.111,6.355,plaster,12)
    for sign in [-1,1]:
        for a,b,h in [(.241,3.326,5.341),(3.585,6.548,6.556)]:
            grid([[(sign*h,y,z) for y in [-10.892,10.892]] for z in [a,b]],greenpane)
            grid([[(x,sign*10.892,z) for x in [-h,h]] for z in [a,b]],greenpane)
            for y in np.arange(-10.754,10.866,1.433):box((sign*h,y,(a+b)/2),(.041,.067,b-a),steel)
            for x in np.arange(-h,h+.021,1.245):box((x,sign*10.892,(a+b)/2),(.039,.059,b-a),steel)
        for i in range(6):
            C=T(sign*4.146,-7.814+i*2.736,3.538,-pi/2*sign)
            fillet(C,(0,0,.19),(.918,1.744,.147),.036,carbon)
            for k in [-1,1]:beam((k*.418,-.328,.18),(k*.414,.161,1.146),.071,.072,steel,C)
            box((0,.139,1.262),(.792,.197,.367),carbon,C)
    box((0,.98,3.243),(5.63,9.734,6.354),servicewall)
    finish("Fitness / Two levels and glass gallery")
    still("87 Morning studio",B,(19.413,-25.389,1.709),(-1,1,2.731),30)
services()
palm_court()
gym()
shophouse("Boutique",loc(384,282,1.777,.047),16.213,7.655,3.71)
shophouse("Dive centre",loc(372,220,1.788,pi+.357),12.782,21.726,3.948)

def guest_lobby():
    B=loc(335,257,1.813,-pi/2+.051)
    clean_rectangle(B,(-6.624,6.624,-13.826,13.827))
    start(B)
    box((0,0,.06),(12.883,25.466,.225),slab)
    for i in range(176):box((0,-12.583+i*.144,.191),(2.19,.142,.065),deckwood[i%3])
    for q in (-1,1):
        for y in [-7.633,.0,7.633]:
            C=T(3.688*q,y,.181,pi*.5*q)
            cyl((0,0,.063),2.361,.134,cinder,53,C)
            for theta in np.linspace(-1.462,4.527,91):
                x=2.178*cos(theta);v=2.178*sin(theta)
                if v>1.756:continue
                h=1.941-.611*sin(theta)+.084*cos(theta*3)
                box((0,0,h/2),(.084,.092,h),teakcut,C@T(x,v,.082,theta))
            lathe((0,0,.077),[(0,.0),(.248,.0),(.076,.097),(.076,.519),(.673,.54),(.673,.628),(0,.628)],oak,28,C)
            for k in [-1,1]:
                chair_at(C@T(1.079*k,-.05,.127,k*pi/2),False,False)
    finish("Welcome lounge / Six timber alcoves")
    bowroof(B,12.343,22.673,3.052,1.896,1.742,"Welcome lounge",True)
    start(B)
    for sign in (-1,1):
        for y in np.linspace(-11.32,11.32,9):
            for k in [-1,1]:beam((sign*5.756,y,.047),(sign*6.129,y+1.177*k,3.071),.147,.133,carbon)
        for y in [-6.994,-.212,7.01]:
            lathe((sign*3.684,y,2.887),[(.116,-.216),(.368,.11),(.229,.24),(.044,.246)],weave,24)
            cyl((sign*3.684,y,2.834),.129,.133,cove,18)
    finish("Welcome lounge / Diagrid")
    still('91 Welcome',B,(.09,-17.211,1.58),(.143,5.312,1.582),26)
    return B
def young_guests():
    B=loc(402,252,1.812,pi/2+.035)
    clean_rectangle(B,(-6.433,6.433,-13.69,13.687))
    start(B)
    # White organic shell, curved trim and dark circular openings.
    def parametrise(t,v,r=0.0):
        a=t*(1.571-.386*abs(v)**5)
        R0=6.533+.387*cos(7*v)+r
        return (R0*sin(a),v*(12.738+.857*cos(a)),.018+cos(a)*(5.663+.461*sin(v*6.58)+r))
    grid([[parametrise(t,v) for t in np.linspace(-1.,1.,58)] for v in np.linspace(-1,1,57)],linenroof)
    for v in np.linspace(-1,1,9):
        pipe([parametrise(t,v,.023) for t in np.linspace(-1,1,55)],.041,ivoryframe,n=8)
    for side in [-1,1]:
        pipe([parametrise(t,side,-.039) for t in np.linspace(-1,1,51)],.143,ivoryframe,n=9)
        for j in range(4):
            C=T(*parametrise(side*.436,-.749+j*.5,.113))@R(side*.643,'Y')
            cyl((0,0,0),.612,.063,steel,36,C)
            cyl((0,0,.044),.559,.044,serviceglass,36,C)
    box((0,-1.813,1.644),(8.532,17.25,3.267),slab)
    box((0,6.977,1.396),(6.116,.132,2.679),serviceglass)
    for i in [-1,1]:
        box((i*3.276,7.02,1.396),(.576,.186,2.687),woodseat)
        box((i*4.948,7.887,1.364),(1.01,6.461,2.677),slab)
    for i in range(4):box((0,7.014+i*.147,2.84),(9.163,.161,.426),ivoryframe)
    for i in range(37):box((0,6.939+i*.156,.056),(9.336,.152,.13),deckwood[i%3])
    finish("Kids Club / Scalloped shell & portholes")
    for j in range(27):
        B0=atgrade(B,6.789 if j%2 else -6.87,U(-11.2,11.26),U(0,tau),.03)
        brush_in(B0,pick(["Screw pine / 1","Littoral shrub / 2","Littoral shrub / 3"]),U(.713,1.311),"Kids Club / Garden")
    return B
def rotunda():
    B=loc(370,253,1.813,pi)
    clean_rectangle(B,(-6.2,6.2,-5.918,5.98))
    start(B)
    cyl((0,0,.085),5.121,.176,slab,70)
    cyl((0,0,.176),4.967,.066,lawn,72)
    for j in range(26):
        t=j*tau/26
        C=T(4.53*cos(t),4.53*sin(t),0,t)
        fillet(C,(0,0,.331),(.921,1.076,.218),.066,servicewall,4)
        if j%4==0:
            cyl((0,0,.527),.079,.213,carbon,12,C)
            cyl((0,0,.625),.081,.074,cove,12,C)
    for j in range(14):
        t=j*tau/14;r=U(.037,1.217)
        B0=T(r*cos(t),r*sin(t),.196,t)
        rod((0,0,0),(.68,0,U(.637,1.641)),.346,limestone if 'limestone' in globals() else cinder,7,B0,.085)
    finish("Plaza / Round planter")
    for j in range(39):
        t=j*2.4;d=U(1.,4.107)
        brush_in(B@T(d*cos(t),d*sin(t),.177,t),pick(["Screw pine / 2","Littoral shrub / 1","Littoral shrub / 2"]),U(.61,1.009),"Plaza / Planting")
    still("92 Plaza",B,(-12.346,7.68,1.537),(.318,-1.758,1.437),24)
guest=guest_lobby();young_guests();rotunda()
def pathdetails():
    start(N)
    for j in range(4,165,4):
        p=spine[j];d=spine[j+1]-p;n=V((-d.y,d.x)).normalized()
        q=p+n*(1.719 if (j//4)%2 else -1.719)
        z=level(q)
        cyl((*q,z+.304),.063,.731,walnut,16)
        cyl((*q,z+.667),.073,.114,powder,16)
        for i in range(3):cyl((*q,z+.632+.041*i),.081,.012,carbon,16)
        cyl((*q,z+.761),.087,.066,carbon,16)
    finish("Coconut walk / Recessed path lamps",.0019)
    for nm,i,step,l in [('09',44,7,35),('10',31,7,29),('55',98,7,32)]:
        o=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(nm+' '))
        o.location=N@V((*spine[i],3.375))
        o.rotation_euler=(N@V((*spine[i+step],3.206))-o.location).to_track_quat('-Z','Y').to_euler()
    for nm,i,step,l in [('93 Westward',74,4,30),('94 Approach Hawker',150,8,32),('95 Turn',110,5,26),('96 Follow',17,6,33)]:
        still(nm,N,(*spine[i],3.391),(*spine[i+step],3.247),l)
pathdetails()
rng.setstate(village_seed)

