"""From the south beach to the north-west pier. Three distinct structural shells.
Site plan bearings fit the offshore ends of the photographed walkways.
"""
remove('13')
moor_rng=rng.getstate()
rng.seed(512213)
group("Resort  /  Over-water pavilions")
def offshore(p,q):
    p=V(xy(*p));a=atan2(p.y-q.y,p.x-q.x)-pi/2
    return N@T(*p,2.2,a)
arrival=offshore((251,224),berth)
pearl=offshore((416,392),V(xy(414,342)))
spahouse=offshore((806,127),V(xy(732,198)))
def reach(B,point,dist,width=2.6):
    p=N.inverted()@B@V((0,-dist,0))
    boardwalk([point,V(p[:2])],width,{})
reach(arrival,berth,14.024,2.821)
reach(pearl,V(xy(414,334)),13.57,2.728)
reach(spahouse,V(xy(732,198)),19.02,2.461)
linenroof=mat('PTFE canopy • milk','efefeb',.601,0,'ffffff',(51,59,68),.00037)
trans=node('BsdfTranslucent',147,354,Color=color('fffaf4'))
mix=node('MixShader',485,169);mix.inputs[0].default_value=.129
link(trans,mix,2);link(bs,mix,1);link(mix,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
ivoryframe=mat('Frame • porcelain','e2e4e3',.358,.34)
nightglow=mat('Soffit • warm white','ffdb9c',.387,0,emit=2.99)
seasalts=mat('Steel • salt bloom','524e4c',.372,.31,'7a7569',(5,10,21),.0106)
teakcut=measured("Turning rail • oak","plywood",(.173,1.18,.007),(.413,.019,.643),'754527','bd8a63',.419,.00073)
def pier_bow(B,width,length,tip,tail,decking,rails=True):
    start(B)
    W=width/2
    L=length/2
    # Longitudinal grouped deck planks, timber skirt with open shadow gaps.
    for x in np.linspace(-W+.073,W-.073,round(width/.149)):
        k=sqrt(max(0,1-(x/W)**2))
        a=-L-tail*k;b=L+tip*k
        box((x,(a+b)*.5,-.055),(.146,b-a,.111),pick(decking))
    for y in np.linspace(-L,L,ceil(length/2.93)+1):
        box((0,y,-.277),(width-.261,.287,.306),ironbark)
        for x in [-W+.48,-.15,W-.48]:
            cyl((x,y,-3.224),.174,6.074,ironbark,14)
            cyl((x,y,-.598),.188,.559,steel,14)
            cyl((x,y,-2.081),.186,.509,seasalts,14)
    for x in [-W+.292,.0,W-.292]:box((x,0,-.231),(.292,length+.143,.343),ironbark)
    for sign in [-1,1]:
        for z in [-.104,-.227,-.351,-.475]:
            box((sign*W,0,z),(.039,length,.098),decking[2])
        if rails:
            for z in [.364,.737,1.091]:
                rod((sign*(W-.077),-L,z),(sign*(W-.077),L,z),.024 if z>1 else .005,railmat,8)
            for y in np.linspace(-L,L,ceil(length/1.368)+1):
                cyl((sign*(W-.077),y,.522),.022,1.141,steel,9)
    for side,end in [(-1,tail),(1,tip)]:
        def arcpoint(t,h=.0,r=0):
            return ((W+r)*cos(t),side*(L+(end+r)*sin(t)),h)
        for z in (-.104,-.238,-.371,-.497):
            grid([[arcpoint(a,z+k) for a in np.linspace(0,pi,69)] for k in (-.054,.052)],decking[2])
        if end>1.03:
            for t in np.linspace(.343,pi-.334,5):
                cyl(arcpoint(t,-3.11,-.649),.154,5.947,ironbark,12)
                cyl(arcpoint(t,-2.103,-.649),.166,.569,seasalts,12)
            if not rails:continue
            for m,n in ([(0,pi)] if side>0 else [(0,1.166),(1.955,pi)]):
                for z in (.312,.689,1.079):
                    pipe([arcpoint(t,z,-.076) for t in np.linspace(m,n,33)],.029 if z>1 else .008,walnut if z>1 else steel,n=7)
                for t in np.linspace(m,n,17):
                    cyl(arcpoint(t,.521,-.076),.019,1.116,steel,8)
    finish("Marine works / Timber pier & skirt")
def serif(text,B,size,m,title):
    # Native editable text with no external font file.
    data=bpy.data.curves.new(title,'FONT')
    data.body=text;data.size=size;data.space_character=1.035
    data.align_x='CENTER';data.align_y='CENTER';data.materials.append(m)
    data.extrude=.022*size;data.bevel_depth=.0036*size;data.bevel_resolution=2
    o=obj(title,data);o.matrix_world=B
    return o
def arrival_lounge(B):
    pier_bow(B,13.973,20.874,4.925,4.082,pierboards,False)
    start(B)
    # Three side scallops. Each arch meets separate plated feet at water level.
    # Three low scallops, a rising crown at the seaward end and a
    # slight saddle on the shoreward side. Controlled by the beach photograph.
    def width_angle(t):
        return 1.982-.607*max(0.,sin(3*pi*t)**2)**.282
    def shell(t,u,ex=0.):
        a=u*width_angle(t)
        end=abs(t-.5)*2
        y=18.822*(t-.5)+3.008*(1.-abs(u)**1.693)*end**4*(1 if t>.5 else -1.)
        crown=4.531+1.33*exp(-((t-.79)/.283)**2)-.146*sin(2*pi*t)+.248*end**4
        arch=(cos(a)-cos(1.982))/(1.-cos(1.982))
        z=.211+(crown-.211)*arch+ex*cos(a)
        return ((6.386+.094*cos(6*pi*t)+ex)*sin(a),y,z)
    # Reinforced translucent membrane and rolled seam strips.
    ts=np.linspace(0.,1.,181);us=np.linspace(-1.,1.,81)
    grid([[shell(t,u) for u in us] for t in ts],linenroof)
    for j in range(4):
        t=j/3
        pipe([shell(t,u,-.089) for u in us],.109,ivoryframe,n=17)
        pipe([shell(t,u,.014) for u in us],.023,linenroof,n=11)
        for i in [-1,1]:
            p=V(shell(t,i,-.056))
            box((p.x,p.y,.054),(.636,.804,.107),ivoryframe)
            for k in (-1,1):
                for l in (-1,1):cyl((p.x+k*.231,p.y+l*.299,.119),.021,.044,steel,10)
            pipe([p,V((p.x,p.y,.124))],.139,ivoryframe)
            for h in [-.919,-.676,-.342,-.01,.343,.68,.919]:
                a=V(shell(t,h,-.168));b=V(shell(t,h,-.27))
                rod(a,b,.077,steel,14)
    for side in [-1,1]:
        for j in range(3):
            pipe([shell(t,side,-.021) for t in np.linspace(j/3,(j+1)/3,88)],.096,ivoryframe,n=16)
        for j in [.243,.498,.756,.947]:
            def longrib(t):
                f=width_angle(t)
                return shell(t,j*side/f,-.063)
            pipe([longrib(t) for t in ts],.048,ivoryframe,n=9)
        for i in range(14):
            y=-10.11+i*1.542
            cyl((side*6.859,y,.359),.031,.758,ivoryframe,12)
            box((side*6.859,y,.741),(.087,1.562,.066),railmat)
            box((side*6.847,y,.683),(.051,1.551,.017),nightglow)
    pipe([shell(t,0,-.059) for t in ts],.052,ivoryframe,n=9)
    for h in [-.877,-.581,-.274,.274,.581,.877]:
        pipe([shell(t,h/width_angle(t),.0029) for t in ts],.0041,ivoryframe,n=6)
    finish("Arrival / Three arches • tensioned white canopy")
    start(B)
    for sign in [-1,1]:
        C=T(0,0,0,0 if sign>0 else pi)
        for j in range(13):
            a=-1.141+j*.189
            D=C@T(3.661*cos(a),3.667*sin(a),0,a)
            box((-.076,0,.208),(.899,.698,.406),teakcut,D)
            fillet(D,(-.071,0,.451),(.898,.678,.16),.047,seatpad)
            fillet(D@T(.257,0,.703)@R(.112,'Y'),(0,0,0),(.191,.683,.562),.057,linen)
        for z,k in ((.129,.036),(.908,.04)):
            pipe([C@V((4.066*cos(a),4.066*sin(a),z)) for a in np.linspace(-1.238,1.238,68)],k,cove if z<.7 else maple)
        grid([[C@V((4.106*cos(a),4.106*sin(a),z)) for a in np.linspace(-1.23,1.23,68)] for z in (.136,.944)],teakcut)
    lathe((0,0,.02),[(0,0),(.817,.0),(.678,.323),(.944,.354),(.957,.42),(.903,.455),(0,.455)],teakcut,52)
    lathe((0,0,.489),[(.183,0),(.271,.206),(.161,.354),(.149,.429),(.13,.436)],jade,27)
    finish("Arrival / Curved seats and vase")
    start(B)
    D=T(-2.64,-9.751,0,.121)
    for k in [-1,1]:
        box((k*2.128,0,.193),(.38,.371,.336),woodseat,D)
    box((0,0,.439),(5.197,.523,.542),pierboards[0],D)
    finish("Arrival / Driftwood")
    serif('WESTIN',B@D@T(0,0,1.159,pi)@R(pi/2),1.148,carbon,"Arrival / Sign")
    # Boarding stair and floating dock adjacent to the seaplane
    start(B)
    for sign in [-1,1]:
        for i in range(9):
            x=3.588*sign;y=13.744+i*.327
            box((x,y,-.132-i*.171),(2.177,.352,.126),deckwood[i%4])
            for j in [-1,1]:
                if i%2==0:cyl((x+j*.981,y,.304-i*.171),.019,.973,steel,10)
        for k in [-1,1]:
            rod((3.588*sign+.982*k,13.432,.946),(3.588*sign+.982*k,16.443,-.617),.032,walnut)
        for j in range(6):cyl((sign*5.327,14.943+.946*j,-1.688),.029,1.984,steel,10)
    box((0,18.254,-1.989),(11.84,4.647,.776),ironbark)
    for j in range(31):box((0,15.992+j*.149,-1.585),(11.847,.144,.065),pierboards[j%3])
    for j in range(12):
        A=T(j*.947-5.241,20.658,-1.833)@R(pi/2)
        lathe((0,0,0),[(.194,-.083),(.303,-.061),(.318,.057),(.296,.103),(.198,.116),(.194,-.083)],carbon,23,A)
    A=T(5.336,15.991,-1.143)@R(pi/2)
    pipe([(.343*cos(t),.343*sin(t),0) for t in np.linspace(0,tau,62)],.076,scarlet,A,n=12,loop=True)
    for i in range(4):
        a=pi*(.25+.5*i)
        pipe([(.343*cos(t),.343*sin(t),0) for t in np.linspace(a-.151,a+.151,9)],.079,enamel,A,n=12)
    finish("Arrival / Boarding pier, timber ladders & fenders",.004)
arrival_lounge(arrival)
still("60 Cloud pavilion",arrival,(.01,14.218,1.654),(.18,-6.552,1.534),21,(0,.044))
still("61 Lagoon lounge",arrival,(3.13,6.512,1.332),(-.268,1.192,1.532),22)
still("62 Arrival",arrival,(-23.681,38.261,2.143),(.684,3.231,1.296),31)

part('waterflight')
if (here/'retreats.py').is_file():part('retreats')
rng.setstate(moor_rng)
