"""Twilight at the south pool, including the two waters and hurricane light."""
poolseed=rng.getstate()
rng.seed(20231211)
group("South beach  /  Last light")
def clear_vessel(title,c,transmission,rough,roughness0):
    m=mat(title,c,rough)
    bs.inputs["IOR"].default_value=1.463
    bs.inputs["Transmission Weight"].default_value=transmission
    bs.inputs["Coat Weight"].default_value=.123
    co=node("TexCoord",-942,-227)
    n=node('TexNoise',-622,-279,Scale=442,Detail=3.1,Distortion=.021)
    link(co,n,0,"Object")
    bp=node("Bump",-193,-341,Strength=.109,Distance=.000054)
    link(n,bp,"Height");link(bp,bs,"Normal")
    mapcurve(n,bs,"Roughness",[(.238,roughness0),(.674,rough)],-287,-98)
    t=node("BsdfTransparent",108,283,Color=(.94,.951,.941,1))
    if title.startswith('Dew / blown'):
        sep=node('SeparateXYZ',-678,614);link(co,sep,0,'Object')
        # Gentle taper of the transmitted spill in the thick, cold bottom band.
        white=node('ValToRGB',-288,717)
        e=white.color_ramp.elements
        for k,(z,c0) in enumerate([(.891,.007),(.9,.092),(.908,.158),(.918,.092),(.941,.036),(.982,.004),(1.,.003)]):
            x=e[k] if k<2 else e.new(z)
            x.position=z;x.color=(c0,c0*.966,c0*.852,1)
        white.color_ramp.interpolation='EASE'
        link(sep,white,0,2);link(white,bs,"Emission Color")
        bs.inputs["Emission Strength"].default_value=.495
    ray=node("LightPath",-154,521)
    mix=node("MixShader",455,222)
    link(ray,mix,0,'Is Shadow Ray');link(bs,mix,1);link(t,mix,2)
    link(mix,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
    return m
frosted=clear_vessel('Dew / blown glass','f5f5ec',.937,.224,.136)
clearneck=clear_vessel('Swing-top neck','f3ebdf',.941,.138,.056)
chimney=clear_vessel('Hurricane light / chimney','fff6e7',1.,.035,.014)
labelgrey=mat("Etched label","745b43",.447,.19,emit=.046)
leatherseal=mat("Seal • terracotta","9f3626",.676)
wax=fruitmat("Beeswax","be852e","f4b942",67,.488,.0004,.144)
bees=bs
bees.inputs['Subsurface Weight'].default_value=.26
bees.inputs['Subsurface Scale'].default_value=.024
waxcoords=node('TexCoord',-935,528)
split=node('SeparateXYZ',-713,507);link(waxcoords,split,0,'Object')
mapcurve(split,bees,"Emission Color",[(.017,"311604"),(.129,"ffb632"),(.076,"bd4904"),(.103,"ff840d")],-363,544,2)
bees.inputs["Emission Strength"].default_value=.688
muted=fruitmat("Stone / pool lamp","312a20","5d4c3f",92,.43,.00057)
fwick=mat("Candle • fire","ffb12b",.089,emit=22)
fcore=mat("Candle • flame core","fff2a0",.082,emit=47)
part('wick')
led=mat("Ceramic pool light","e0f8b6",.25,emit=2.67)
poolglass=mat("Water • cool", "f2f8fa",.023);bs.inputs["Transmission Weight"].default_value=.998;bs.inputs["IOR"].default_value=1.333
ray=node("LightPath",-61,392);mix=node("MixShader",451,191)
tr=node("BsdfTransparent",142,274,Color=(.934,.966,.983,1))
link(ray,mix,0,'Is Shadow Ray');link(bs,mix,1);link(tr,mix,2)
link(mix,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
# Short luminous caustic in the thick punt formed by the pool lights behind the bottles.
punt=mat("Dew / gathered light","d0d8ce",.131)
bs.inputs['Transmission Weight'].default_value=.693;bs.inputs['IOR'].default_value=1.46
bs.inputs['Emission Color'].default_value=(.74,.731,.669,1)
bs.inputs['Emission Strength'].default_value=.018
ledgewood=measured("Palm deck / teak","wood_table_001",(1.628,.031,.01),(.034,.599,.01),"382519","714a30",.385,.00032,(.237,.119),.103)
lightobjects=[]
lighting_elements=[]
dayobjects=[o for o in s.objects if o.name.startswith(('Island Kitchen / Shades and sun beds','Island Kitchen / Basket hoods'))]
def warmspot(C,p,target,power,colour,r=.137,angle=1.129):
    l=lamp(p,power,r,C,colour,'SPOT')
    l.rotation_euler=(C@V(target)-C@V(p)).to_track_quat('-Z','Y').to_euler()
    l.data.spot_blend=.729;l.data.spot_size=angle;l.visible_transmission=False
    lightobjects.append((l,power))
    return l
def glow(C,p,power,colour,r=.096):
    o=lamp(p,power,r,C,colour,'POINT')
    o.visible_transmission=False
    lightobjects.append((o,power))
    return o
def carafe(C,h):
    # Condensed lower half, transparent shoulder, ceramic stopper with a metal bail
    lathe((0,0,0),[(0,.008),(.026,.007),(.034,.002),(.039,.002),(.041,.005),(.041,.012),(.041,.156),(.04,.168),(.037,.182),(.036,.187),(.033,.184),(.037,.162),(.037,.012),(.031,.011),(.024,.013),(0,.014)],frosted,72,C)
    lathe((0,0,0),[(.036,.187),(.029,.2),(.018,.226),(.014,.245),(.0137,.291),(.0174,.296),(.0178,.306),(.0159,.31),(.0121,.31),(.012,.248),(.015,.229),(.026,.201),(.033,.184)],clearneck,72,C)
    lathe((0,0,0),[(0,.014),(.031,.014),(.03643,.021),(.03643,min(.149,h-.001)),(.03621-.186*max(0.,h-.15),h),(.03577-.197*max(0.,h-.15),h+.0017),(.029,h+.0006),(.006,h),(.001,h)],poolglass,54,C)
    lathe((0,0,.0067),[(.018,.002),(.024,.0011),(.031,0.),(.035,.002),(.035,.0034),(.03,.002),(.023,.0034)],punt,72,C)
    cyl((0,0,.311),.0179,.004,leatherseal,36,C)
    lathe((0,0,0),[(.009,.31),(.011,.319),(.0177,.32),(.019,.327),(.017,.333),(0,.333)],brushed,44,C)
    for k in [-1,1]:
        pipe(spline([(k*.009,.007,.32),(k*.016,.006,.321),(k*.018,.003,.319),(k*.02,-.003,.296),(k*.019,-.007,.277),(k*.016,-.012,.27),(k*.006,-.017,.274)],6),.00143,brushed,C,8)
        rod((k*.009,.001,.282),(k*.017,.001,.275),.0019,steel,8,C)
    pipe([(.017*cos(t),.017*sin(t),.272) for t in np.linspace(0,tau,41)],.00152,brushed,C,n=8,loop=True)
    pipe([(.009*cos(t),-.017,.267+.006*sin(t)) for t in np.linspace(0,tau,31)],.00116,brushed,C,n=8,loop=True)
    # small droplets, denser near the meniscus
    for k in range(183):
        a=U(0,tau);z=U(.026,.182)
        r=.0411 if z<.157 else .041-.168*max(0.,z-.157)
        ra=U(.00034,.00092)
        oval(C,(r*cos(a),r*sin(a),z),(ra,ra,ra*U(1.,2.133)),optic,5)
    fine_dew(C)
    for txt,sz,z in [('THE WESTIN',.0108,.115),('MALDIVES',.0049,.103),('M I R I A N D H O O',.0029,.095),('Pure still water',.0049,.042)]:
        for j,ch in enumerate(txt):
            if ch==' ':continue
            a=(j-(len(txt)-1)/2)*sz*.666/.0416
            D=C@T(a=a)@T(0,-.04159,z)@R(pi/2)
            serif(ch,xf@D,sz,labelgrey,"Glass letter")
def candle(A):
    start(A)
    lathe((0,0,0),[(0,0),(.058,.0),(.061,.007),(.061,.043),(.058,.051),(.051,.051),(.048,.042),(.002,.044)],walnut,54)
    lathe((0,0,0),[(0,.02),(.042,.02),(.045,.027),(.044,.113),(.043,.124),(.039,.128),(.033,.121),(.021,.119),(.0,.116)],wax,66)
    lathe((0,0,0),[(.056,.05),(.058,.209),(.058,.213),(.057,.214),(.056,.212),(.0544,.052)],chimney,72)
    small_flame()
    flame_mesh=finish("Table 11 / Candle in amber glass")
    # Native deformation of the two flame shells, anchored at the tip of the wick.
    flame_mesh.shape_key_add(name='Burning')
    flame_faces=[i for f in flame_mesh.data.polygons if flame_mesh.data.materials[f.material_index] in (fcore,fwick) for i in f.vertices]
    for k in (0,1):
        key=flame_mesh.shape_key_add(name='Flame lean '+str(k+1))
        for index in set(flame_faces):
            pt0=key.data[index].co
            r=max(0.,(pt0.z-.122)/.028)
            pt0.x+=.0068*r**1.78*(-1 if k else 1)
            pt0.y+=.0023*r*r
            pt0.z+=r*(.0045 if k else -.0021)
        key.slider_min=-1
        for f in range(1,2304,3):
            key.value=.429*cos(f*(.723+k*.154)+.26)+.391*sin(f*(.438+k*.177)-k)
            key.keyframe_insert('value',frame=f)
    glow(A,(.001,.0,.144),.584,(1,.37,.048),.0136)
    glow(A,(.0,-.022,.127),.164,(1,.23,.038),.0221)
    glow(A,(.0,0,.088),.334,(1,.232,.041),.031)
def lastlight():
    # Place the camera first, then reconstruct the four corners of the table in its own coordinates.
    X=P@T(-11.313,5.723,.0,radians(74.763-90))
    B=X@T(.190,.371,.893,-.547)
    start(B)
    box((0,.011,-.039),(.717,.71,.078),ledgewood)
    box((0,.011,-.4),(.134,.134,.744),carbon)
    box((0,.011,-.7505),(.573,.591,.057),ebony)
    chair_at(T(.623,.036,-.779,pi/2+.018),False,False)
    chair_at(T(-.033,-.642,-.779,.126),False,False)
    finish("Island Kitchen / Evening table",.0051)
    start(X)
    carafe(T(.0598,.568,.891,.427),.159)
    carafe(T(.253,.658,.891,.077),.169)
    finish("Table 11 / Two bottles, frosted & chilled")
    # The brass candle holder is set slightly behind the front carafe.
    candle(X@T(.15,.62,.893))
    front=softbox(X,(-.547,-.072,1.571),(.191,.54,1.003),.666,.671,1.249,(1,.927,.873))
    front.visible_transmission=False
    front.visible_glossy=False
    lightobjects.append((front,1.249))
    rim0=softbox(X,(.665,.577,1.494),(.27,.624,1.1),.317,.705,.358,(1,.811,.673))
    rim0.visible_transmission=False
    rim0.visible_glossy=True
    lightobjects.append((rim0,.358))
    edge=softbox(X,(-.085,.895,1.111),(.152,.612,1.05),.049,.411,.174,(1.,.841,.644))
    edge.visible_glossy=False;edge.visible_transmission=True
    lightobjects.append((edge,.174))
    for u,v in [(.059,.565),(.251,.656)]:
        glow(X,(u+.002,v+.037,.919),.0088,(.962,.926,.843),.027)
    anglecam('88 Bottle light',X,(-.191,-.031,1.261),61.672,-13.141,29.56,1.521,(.724,5.87))
    anglecam('89 At the rim',P,(-10.562,10.874,1.731),33.17,-4.429,32.31,1.667)
    anglecam('90 South pool',P,(-17.681,22.715,1.678),-34.781,-2.087,24.812,1.81)
    start(P)
    # Teak daybeds left without cushions after sunset
    for x in [-19.248,-15.421,-9.081,-5.481,.1,4.564,8.744,14.452,19.103]:
        y=9.614 if x==-9.081 else 9.131
        shutshade(T(x,y,.221)@Matrix.Scale(.758,4))
        for k in [-1,1]:
            D=T(x+k*.708,y+.221,.248)
            for sign in (-1,1):
                for q in (-1,1):
                    box((sign*.32,q*.851,.122),(.047,.054,.252),walnut,D)
                box((sign*.329,0,.258),(.037,1.951,.064),walnut,D)
            for u in np.linspace(-.914,.917,28):box((0,u,.314),(.697,.063,.032),teakcut,D)
    evening_beds=finish("Island Kitchen / Parasols lowered")
    # The group left outside after dark is the folded, unlit charcoal set.
    greyfold=spun("Shade • carbon fabric","221e19","484039",89)
    seamfold=spun("Shade • slate edge","1c1916","342e2c",111)
    for a,m0 in enumerate(evening_beds.data.materials):
        if m0==greycanvas:evening_beds.data.materials[a]=greyfold
        if m0==coolcanvas:evening_beds.data.materials[a]=seamfold
    lighting_elements.append(evening_beds)
    start(P)
    # Pool light niches, torches and rope detail
    for j in range(7):
        x=-9.16+j*3.106
        A=T(x,11.113,-.449)@R(-pi/2)
        cyl((0,0,0),.119,.062,steel,32,A)
        cyl((0,0,.034),.089,.023,led,28,A)
        warmspot(P,(x,11.266,-.476),(x+.393,17.016,-1.216),247.96,(.995,1,.337),.156,.622)
        glow(P,(x,11.715,-.541),13.3,(.899,1,.234),.167)
        l=softbox(P,(x+.148,13.707,-.452),(x+.35,14.406,-1.033),.264,3.512,95.06,(.994,1,.275))
        l.visible_transmission=False
        lightobjects.append((l,95.06))
        glow(P,(x+.268,15.071,-.65),5.262,(.968,1,.218),.48)
    # Soft underwater scatter between fittings. Long shape of the light is visible in the photo.
    l=softbox(P,(.008,18.923,-.107),(.01,18.716,-.881),21.11,.277,191.2,(.703,1.,.736))
    l.visible_transmission=False
    lightobjects.append((l,191.2))
    for x in np.linspace(-10.91,10.89,7):
        A=T(x,19.206,.277)
        cyl((0,0,.134),.098,.269,muted,15,A)
        cyl((0,0,.207),.112,.046,gold,15,A)
        cyl((0,0,.22),.077,.151,cove,12,A)
        cyl((0,0,.301),.092,.019,carbon,16,A)
        glow(P,(x,19.206,.468),.43,(1,.651,.245))
    for x,y in [(-14.566,28.589),(-9.827,28.251),(-5.835,27.122),(-1.362,26.113),(3.817,24.633),(7.899,23.961),(12.909,22.995)]:
        p=scape(P,x,y)
        cyl((x,y,p+.688),.0144,1.441,carbon,11)
        lathe((x,y,p+1.399),[(.041,-.224),(.078,-.045),(.087,-.022),(.059,-.012)],woodseat,18)
        oval(I,(x,y,p+1.423),(.034,.034,.072),fwick)
        glow(P,(x,y,p+1.456),1.51,(1,.575,.144))
    finish("Island Kitchen / Pool lighting and torches")
    for x in [-19.4,-15.1,-10.8,-6.5,-2.17,2.17,6.49,10.8,15.1,19.4]:
        for y in (1.532,5.66):
            warmspot(P,(x,y,3.13),(x,y+.146,.18),59,(1,.601,.316),.18,1.825)
        warmspot(P,(x,4.233,5.442),(x,1.864,3.646),41,(1,.639,.368),.23,1.57)
    for i in range(5):
        warmspot(K,(-6.612+i*3.315,3.871,3.187),(-6.731+i*3.315,2.137,.7),55,(1,.718,.473),.254,1.71)
    for B,ys in [(arrival,[-7.2,0,7.2]),(pearl,[-6.3,2.15,7.867]),(spahouse,[-14,4,14])]:
        for y in ys:
            glow(B,(0,y,2.74),69,(1,.653,.37),1.231)
    # Gentle reflected light above the beach
    for x in [-14.5,-3.522,9.616]:
        glow(P,(x,6.855,4.137),29,(1,.78,.546),1.45)
    for x in [6.,12.3]:
        glow(K,(x,6.818,2.346),67,(1,.615,.268),1.182)
    for x,y in [(18.638,17.412),(13.511,13.923)]:
        warmspot(P,(x,y,1.),(x-1.152,y-.37,7.522),147,(1,.824,.461),.323,1.04)
    # A spreading tree shades the end seen from the two pool photographs.
    for i in range(3):
        x=22.983+.572*cos(i*2.4);y=13.266+.788*sin(i*2.4)
        brush_in(atgrade(P,x,y,1.136+2*i,.082),'Calophyllum / '+str(i+1),1.221+.11*i,'South / Sea almond')
        warmspot(P,(x-1.41,y+.344,.77),(x,y,7.895),841,(.991,.802,.498),.38,1.426)
    for j in range(8):
        x=-16.+j*4.5
        glow(P,(x,7.471,2.945),32,(1,.684,.34),.329)
        warmspot(P,(x,6.695,4.694),(x,8.991,1.671),24,(1,.765,.415),.32,1.15)
    for x in [-8,-4,0,4,8]:
        glow(K,(x,.613,2.319),99.9,(1,.756,.444),.524)
    for x,y in [(11,13),(13.76,14.461),(5.516,13.548),(-6.042,12.846)]:
        warmspot(K,(x,y,.237),(x-1.211,y+.511,7.541),275,(1,.882,.476),.197,1.263)
    for B,pts in [(K,[(-7.,5.),(-3.11,1.6),(2.733,5.01),(8.033,1.078)]),(pearl,[(-3,7.861),(3,7.86),(2.42,-1.04),(-2.67,-3.41)]),(P,[(-18.5,5.),(-11.71,4.84),(4.771,3.71),(17.74,4.)])]:
        for x,y in pts:glow(B,(x,y,2.219),92.3,(1,.759,.546),.613)
    for j in range(9):
        y=-13.763-j*2.191
        for sign in [-1,1]:
            glow(pearl,(sign*1.29+.289,y,.126),3.788,(1,.732,.439),.138)
    for p in [(-8.91,11.8),(9.82,10.917),(14.064,16.298),(-11.761,2.823)]:
        warmspot(K,(*p,.616),(p[0]+.041,p[1]+.157,6.138),206.6,(1,.833,.541),.188,1.004)
    glow(P,(12.471,9.86,1.656),74,(1,.644,.337),.612)
lastlight()
def switch_lights(key):
    dark=key in ['after','lights','blue']
    for light,watts in lightobjects:
        boost=1.471 if key=='lights' else 1.117 if key=='blue' else .023 if watts==841. else .44 if watts>45 and light.location.z>2.793 else 1.
        light.data.energy=watts*boost if dark and (not light.get('night_only') or key=='lights') else .0
    for item in lighting_elements:item.hide_render=not dark
    for item in dayobjects:item.hide_render=dark
    for me in [fcore,fwick,led]:
        n=next(op for op in me.node_tree.nodes if op.type=='BSDF_PRINCIPLED')
        n.inputs["Emission Strength"].default_value=(57 if me is fcore else 29 if me is fwick else 4.7) if dark else .0
switch_lights('noon')
rng.setstate(poolseed)

