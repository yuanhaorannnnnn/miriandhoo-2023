"""Lunch for two at the third bay. Setting inspired by the independent 2024
Hawker table photographs; these are illustrative dishes, not an order record.
"""
group("Hawker  /  Shared lunch")
savedmeal=rng.getstate()
rng.seed(20140724)
porcelain=fruitmat('Bone china / warm ivory','e0e2dc','fffdf8',374,.238,.000016,.374)
enamelrim=mat('Enamel lip / seaweed','143b3f',.216,.375)
mustardplate=fruitmat('Yellow enamel','e1b96c','ffe6a5',337,.234,.000029,.386)
curry=fruitmat("Peanut sauce","602715","b85d24",250,.335,.00074,.261)
paste=fruitmat("Chilli paste","930801","f1270a",544,.238,.00031,.359)
scallion=fruitmat("Scallion / bright","3d8118","afb948",285,.423,.00021,.144)
minttip=fruitmat("Coriander / leaf","14410b","689d14",262,.362,.00036,.138)
bok=fruitmat("Banana leaf","1f4112","648536",329,.401,.00026,.281)
steamrice=fruitmat("Steamed rice","d0c8b4","fffaf5",984,.593,.00193,.095)
ricegrain=fruitmat("Rice grains","e5d6c5","fffdf0",779,.372,.0001,.294)
noodle=fruitmat("Rice ribbons","dbcebc","fff4dd",552,.242,.000063,.365)
rawshoot=fruitmat("Sprout","dbc391","fff9e6",273,.395,.00011,.153)
beef=fruitmat("Simmered fillet","70382c","d69e7c",327,.346,.00047,.281)
poultry=fruitmat("Grilled chicken","673815","bf854c",177,.471,.00121,.089)
# Broken, dry sear across the skewers; keep the existing glaze between marks.
def sear():
    axis=node('VectorRotate',-1070,-510,Angle=-2.06)
    axis.rotation_type='Z_AXIS'
    link(tc,axis,'Vector','Object')
    scale=node('VectorMath',-850,-510)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(101,61,83)
    link(axis,scale,0)
    heat=node('TexNoise',-620,-510,Scale=1,Detail=3.1,Roughness=.62,Distortion=.73)
    link(scale,heat,0)
    mask=node('ValToRGB',-360,-510)
    mask.color_ramp.elements[0].position=.504
    mask.color_ramp.elements[1].position=.61
    link(heat,mask,0)
    char=node('MixRGB',-42,108)
    char.inputs[2].default_value=color('28140c')
    link(mask,char,0)
    link(bs.inputs['Base Color'].links[0].from_node,char,1)
    link(char,bs,'Base Color')
    dry=node('Math',-42,-510)
    dry.operation='MULTIPLY_ADD'
    dry.inputs[1].default_value=.287
    dry.inputs[2].default_value=.397
    link(mask,dry,0)
    link(dry,bs,'Roughness')
sear()
grill=fruitmat("Toasted crumbs","3f1b08","85441c",116,.528,.00025,.05)
cutcucumber=fruitmat("Cucumber flesh","9ca541","e4efb1",292,.259,.00041,.182)
cucumbergreen=fruitmat("Cucumber peel","215226","448116",172,.361,.000256,.155)
shallot=fruitmat("Shallots","94315c","ef97a7",192,.318,.00015,.292)
skewer=fruitmat("Bamboo sticks","985313","c48a41",92,.635,.00046)
broth=fruitmat("Ginger and star anise","886242","d9ae79",154,.114,.000052,.37)
bs.inputs["Transmission Weight"].default_value=.521
bs.inputs['IOR'].default_value=1.341
oil=fruitmat('Fragrant oil','af611c','d9a46b',176,.158,.00001,.348)
bs.inputs["Transmission Weight"].default_value=.412
def vessel(A,r,h,c,liquid,level):
    curve=[(.0,.046),(.371,.002),(.436,.002),(.466,.086),(.581,.151),(.716,.269),(.821,.501),(.986,.927),(1.,.989),(.989,1.),(.968,.97),(.926,.884),(.778,.553),(.662,.301),(.56,.216),(.391,.159),(.0,.156)]
    lathe((0,0,0),[(x*r,z*h) for x,z in curve],c,92,A)
    lathe((0,0,0),[(r*x,h*z) for x,z in [(.977,.891),(1.002,.946),(1.003,.991),(.991,1.017),(.966,.972),(.963,.94)]],enamelrim,92,A)
    # Follow the inner slope up to the meniscus, rather than cutting a cylinder through it.
    lip=level+.00045
    radius=r*(.778+(.926-.778)*(lip/h-.553)/(.884-.553))-.0002
    fill=[(r*x*.99,h*z+.0002) for x,z in reversed(curve[-5:])]
    lathe((0,0,0),fill+[(radius,lip),(radius-.0013,level),(0,level)],liquid,92,A)
def pep(A,n,root,rmax):
    for k in range(n):
        a=U(.0,tau);r=rmax*sqrt(U(0,1))
        q=U(.00053,.00172)
        C=A@T(r*cos(a),r*sin(a),root,a+.285)
        oval(C,(0,0,0),(q,q*U(.369,1.293),q*.587),pick([browning,crust,pepperrock,paste]),6)
def herbs(A,x,y,z):
    for j in range(6):
        a=tau*j/6+U(-.413,.637)
        C=A@T(x+.006*cos(a),y+.006*sin(a),z+U(-.022,-.008),a)@R(U(-.261,.429),'Y')@R(U(-.65,.631))
        rod((-.013,0,-.017),(.014,.0,.009),.000874,scallion,6,C,.00041)
        for side in (-.651,.0,.776):
            D=C@T(.008,.0,.005,side)@R(U(-.45,.154),'Y')@R(U(-.52,.517))
            rows=[]
            for k in range(28):
                t=k/27
                w=.00667*(sin(pi*t)**.738)*(.332+t)*(.847+.258*cos(26*t-.58)+.087*cos(49*t))
                rows.append([D@V((t*.018,v*w,.00091*cos(9*t)+w*abs(v)*.16+.00064*abs(v)*sin(t*14))) for v in [-1.,-.031,.0,.811,1.]])
            grid(rows,minttip,True,False,True)
            pipe([row[2] for row in rows],.00019,scallion,n=5)
def pho(A):
    vessel(A,.111,.077,porcelain,broth,.05566)
    for j in range(113):
        a=U(0,tau);r=.091*sqrt(U(0,1));b=U(.00039,.002421)
        oval(A,(r*cos(a),r*sin(a),.05574),(b,b,.00024),oil,8)
    for j in range(46):
        a=U(0,tau);t0=U(.018,.063)
        C=A@T(.004*cos(a),.005*sin(a),.032+.00049*j,a)
        rows=[]
        for k in range(44):
            t=k/43
            r=t0+.012*sin(t*11+j)+.003*cos(t*21)
            b=5.147*t+.21*sin(10*t)
            rise=.0094*sin(10*t+.57*j)
            twist=1.3*cos(t*9+j)
            rows.append([C@V(((r+q*cos(twist))*cos(b),(r+q*cos(twist))*sin(b),rise+q*sin(twist))) for q in (-.0041,.0041)])
        grid(rows,noodle)
    for i in range(11):
        a=i*2.379;r=U(.038,.062)
        C=A@T(r*cos(a),r*sin(a),U(.052,.067),a-1.524+U(-.335,.667))@R(U(-.468,.413))
        rows=[]
        for t in np.linspace(-1,1,23):
            w=.017*abs(1-t*t)**.291*(1+.116*cos(14*t+i))
            rows.append([C@V((.034*t,w*q,.0042*sin(4*t+i+q)+.0036*cos(7*t+2*q+i)+.0008*sin(27*t+3*q)))for q in np.linspace(-1,1,6)])
        grid(rows,beef)
        for j in [-1,0]:pipe([row[j] for row in rows],.00049,fatty if j else beef,n=6)
    for j in range(77):
        a=U(-pi,pi);r=U(.003,.045)
        h=.096-.611*r+U(-.007,.006)
        C=A@T(r*cos(a),r*sin(a),h,a+U(-1.721,1.606))
        mid=U(-.016,.022)
        end=U(-.024,.018)
        pts=spline([(-.041,mid,.013),(-.006,.004,.003),(.01,.0,.0),(.024,.003,-.011),(.041,end,min(.004,-h+.052))],5)
        pts=[p+V((.0007*cos(12*j+k*.6),.00132*sin(j+.374*k),.00162*sin(.711*k+j))) for k,p in enumerate(pts)]
        pipe(pts,U(.00078,.00141),pick([rawshoot,noodle]),C,7)
        if j%3:oval(C,pts[0],(.0028,.0014,.00142),freshpine,8)
    for k in range(37):
        a=U(0,tau);r=U(.01,.077)
        C=A@T(r*cos(a),r*sin(a),max(.061,.103-r*.723)+U(-.004,.006),a)@R(U(-.7,.7),'Y')
        lathe((0,0,0),[(.00254,.0),(.0031,0),(.00319,.0024),(.00232,.0025),(.00254,.0)],scallion if k%4 else paste,11,C)
    herbs(A,.011,-.006,.106)
    herbs(A,-.009,.014,.123)
    # Enamel tasting spoon with chilli paste
    D=A@T(-.067,.013,.071,1.096)@R(.41)
    lathe((0,0,0),[(.0,.0),(.018,.006),(.023,.018),(.021,.021),(.018,.018),(.0,.003)],porcelain,44,D,1.216)
    fillet(D@T(0,.066,.039)@R(.412),(0,0,0),(.018,.103,.007),.0032,porcelain)
    oval(D,(.0,.0,.013),(.0172,.0204,.0041),paste,32)
    pep(D,22,.0167,.015)
part('satay')
Dine=K@htable[1]@T(0.,.0,.774)
start(Dine)
pho(T(-.262,.013,-.0011,-pi/2-.084))
finish("Beach table / Pho, coriander & chilli")
start(Dine)
satay(T(.257,-.013,-.00104,pi/2+.037))
finish("Beach table / Satay and peanut sauce")
start(Dine)
G=T(.009,.301,-.00396,-.341)
vessel(G,.047,.028,porcelain,broth,.0207)
pep(G,29,.021,.037)
for j in range(7):
    a=U(0,tau)
    o=G@T(.019*cos(a),.019*sin(a),.022,a)
    lathe((0,0,0),[(.003,.0),(.005,.0),(.006,.003),(.004,.003),(.003,.0)],paste if j%2 else scallion,12,o)
finish('Beach table / Stock and chilli')
still('100 Lunch for two',Dine,(-.937,.254,.652),(-.128,.005,.017),54,(.018,-.008),(.887,7.3))
still('101 Pho',Dine,(-.544,.238,.312),(-.255,.009,.065),60,(.0,.0),(.438,7.1))
still('102 Bamboo',Dine,(.647,.289,.453),(.176,.006,.016),62,(0,.0),(.627,7.6))
still('103 Looking out',Dine,(-.863,-.724,.556),(-.207,.431,.113),30,(0,-.024),(1.143,11.))
rng.setstate(savedmeal)
