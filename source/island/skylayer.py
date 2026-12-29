"""Light in the low marine layer. Finite solar disk, an optically thin streak
of alto cloud and a band of broken cumulus on the horizon. Use actual view
directions so that no part of the sky is a card tracked to a camera.
This part only changes the visual radiance at dawn and after sunset.
"""
part('dusk')
def maritime():
    global nt
    nt=s.world.node_tree
    tc=next(n for n in nt.nodes if n.type=='TEX_COORD')
    bg=nt.nodes['Atmosphere']
    normalday=bg.inputs[0].links[0].from_node
    base0=normalday.inputs[1].links[0].from_node
    rays=next(n for n in nt.nodes if n.type=='LIGHT_PATH')
    sep=node('SeparateXYZ',-2703,-1975);link(tc,sep,0,'Generated')
    def mulcol(a,b,x,y,scale=1.,op='MULTIPLY'):
        m=node("MixRGB",x,y)
        m.inputs[0].default_value=scale;m.blend_type=op
        for i,q in enumerate([a,b]):
            if type(q) in [list,tuple]:m.inputs[1+i].default_value=(*q,1.)
            elif q is not None:link(q,m,i+1)
        return m
    def band(v,points,x,y,sock=0):
        m=node("ValToRGB",x,y)
        t=m.color_ramp;t.interpolation='EASE';e=t.elements
        for i,(pos,c) in enumerate(points):
            j=e[i] if i<2 else e.new(pos)
            j.position=pos;j.color=(*c,1) if type(c) is tuple else (c,c,c,1.)
        link(v,m,0,sock)
        return m
    az=node('VectorMath',-2714,-2374);az.operation="DOT_PRODUCT";link(tc,az,0,'Generated');az.name="Solar axis"
    diff=comp('SUBTRACT',1.,(az,'Value'),-2506,-2396)
    disc=comp('MULTIPLY',diff,73020.,-2291,-2531)
    sunmask=band(disc,[(.628,1),(.788,0)],-2071,-2531)
    # Physical angular radius ~16 arcmin. Optical bleed is kept outside the core.
    inner=comp('MULTIPLY',diff,315.,-2286,-2294)
    aerosol=band(inner,[(.0,(7.28,1.465,.041)),(.984,(.021,.007,.001)),(.048,(2.842,.357,.022)),(.239,(1.12,.269,.0144))],-2056,-2212)
    boundary=comp('MAXIMUM',(az,'Value'),0.,-2441,-1921)
    light=comp('POWER',boundary,5.419,-2251,-1916)
    warm=band(light,[(.0,(.026,.18,.392)),(.992,(1.681,1.101,.646)),(.61,(.739,.543,.497))],-2069,-1854)
    zmag=comp('MULTIPLY',(sep,2),2.4,-2506,-1588)
    # linear scene radiances, not display RGB
    blue=band(zmag,[(.0,(.654,.439,.356)),(1.,(.115,.195,.338)),(.14,(.771,.666,.693)),(.34,(.337,.354,.452)),(.786,(.176,.248,.329))],-2153,-1387)
    amber=band(zmag,[(.0,(7.945,2.841,.031)),(1.,(.0,.0,.0)),(.048,(11.162,6.044,.135)),(.18,(4.262,2.873,.708)),(.443,(.87,.518,.214))],-1683,-1574)
    centre=mulcol(amber,warm,-1334,-1632)
    halo=mulcol(centre,aerosol,-1141,-1718,.679,'ADD')
    field=mulcol(blue,halo,-869,-1783,1.,'ADD')
    # Crossed wind layers on a horizontal cloud plane, warped to break up
    # the shoreline symmetry. Separately sampled wisps and thicker clouds.
    def cloud(y,s0,base,elongated,offset,stretch):
        denom=comp("ADD",(sep,2),base,-2636,y)
        scale=comp("DIVIDE",s0,denom,-2448,y-33)
        projection=node("VectorMath",-2247,y);projection.operation='SCALE'
        link(tc,projection,0,'Generated');link(scale,projection,'Scale')
        shape=node("Mapping",-2051,y)
        shape.inputs['Scale'].default_value=(1.,elongated,stretch)
        shape.inputs['Location'].default_value=(offset,.16,1.651)
        shape.inputs['Rotation'].default_value=(.0,.0,.338)
        link(projection,shape,0)
        n=node("TexNoise",-1857,y,Scale=1.,Detail=8.52,Roughness=.613,Distortion=.284,Lacunarity=2.2)
        link(shape,n,0)
        return n
    grains=cloud(-2850,.883,.094,.933,1.61,1.237)
    cloudlet=cloud(-3452,1.268,.214,.616,8.24,2.429)
    wisps=cloud(-4048,1.861,.431,.266,2.41,2.449)
    veil=band(wisps,[(.36,.0),(.731,.703),(.56,.137)],-1551,-4126)
    edge=band(cloudlet,[(.339,.113),(.698,.081),(.448,.632),(.582,.641)],-1513,-3599)
    clouds=band(cloudlet,[(.416,.0),(.68,.942),(.561,.688)],-1504,-3307)
    bank=band(grains,[(.426,.0),(.561,1.),(.491,.661)],-1491,-2876)
    height=band(zmag,[(.0,1.),(.419,.0),(.075,.914)],-1541,-2554)
    thick=comp('MULTIPLY',height,bank,-1198,-2864)
    thin=comp("MULTIPLY",clouds,.676,-1228,-3196)
    strands=comp('ADD',thin,veil,-946,-3357)
    skylight=mulcol(field,(.39,.446,.518),-551,-2253)
    # Lit edges catch the last rays, with a fine break in the lower dark cloud.
    silver=mulcol(halo,edge,-896,-2677)
    backlit=mulcol(skylight,silver,-321,-2311,.551,'ADD')
    high=mulcol(field,backlit,-122,-1912,1.,'MIX');link(strands,high,0)
    cover=mulcol(high,(.194,.187,.215),86,-2152,1.,'MIX')
    link(thick,cover,0)
    # The sun in the source lighting dome and the low solar disk never coincide.
    # The second layer has its own optical rim and carries no second sun.
    texture=mulcol(cover,silver,293,-1917,.059,'ADD')
    # Separate dawn levels. Through the long lens the lower sky reddens at the
    # sea plane, with a luminous strip several degrees above it.
    up=comp('MULTIPLY',(sep,2),6.861,-2011,-4899)
    basal=band(up,[(.0,(1.37,.734,.55)),(1.,(.831,.749,.663)),(.133,(2.368,.894,.549)),(.281,(3.243,1.295,.473)),(.56,(4.937,2.788,.915)),(.753,(1.437,1.212,.762))],-1748,-4808)
    level=band(up,[(.0,.062),(1.,.704),(.165,.221),(.371,.963)],-1631,-5417)
    puffs=cloud(-4873,.899,.154,.655,3.461,3.621)
    scud=cloud(-5472,1.794,.117,.562,6.57,.642)
    canopy=cloud(-6080,1.538,.142,.223,.617,.836)
    lifted=band(puffs,[(.0,.711),(.962,.0),(.211,.754),(.438,.471),(.488,.226),(.521,.0),(.633,.252),(.722,.841)],-1307,-4619)
    veil0=band(canopy,[(.357,.0),(.776,.928),(.465,.023),(.564,.811)],-1576,-5967)
    cover1=band(scud,[(.285,.0),(.779,.0),(.423,.046),(.508,.219),(.573,.956),(.644,.518)],-1169,-5719)
    filament=comp('MULTIPLY',level,cover1,-915,-5734)
    bank0=comp('MULTIPLY',lifted,level,-783,-4753)
    midnight=mulcol(basal,(.181,.219,.242),-582,-4912,1.,'MIX');link(bank0,midnight,0)
    sculpt=mulcol(midnight,(.736,.58,.396),-293,-5031,1.,'MIX')
    haze2=comp('MULTIPLY',level,veil0,-861,-5538)
    link(haze2,sculpt,0)
    sunward=band(up,[(0.,(.967,.298,.021)),(1.,(2.215,1.178,.277)),(.251,(2.971,.883,.019)),(.416,(12.752,5.066,.139)),(.763,(27.647,17.957,3.938))],-824,-6130)
    cloudlight=mulcol(sunward,filament,-426,-5921)
    lit=mulcol(sculpt,cloudlight,22,-5265,.961,'ADD')
    # A narrow Mie-like profile gives a single, continuous radial falloff.
    def scatter(strength,scale,colour,x,y):
        v=comp("MULTIPLY",diff,scale,x,y)
        q=comp("ADD",v,1.,x+176,y)
        density=comp("DIVIDE",strength,q,x+352,y)
        return mulcol(colour,density,x+549,y)
    haze_0=scatter(27.1,126400.,(1.,.135,.012),-1404,-6500)
    haze_1=scatter(2.36,8499.,(1.,.279,.031),-1404,-6931)
    aureole=mulcol(haze_0,haze_1,-572,-6705,1.,'ADD')
    morning=mulcol(lit,aureole,249,-5443,1.,'ADD')
    lowcolour=mulcol((.771,.835,1.),(1.117,1.04,.97),279,-5872,1.,'MIX')
    link(rays,lowcolour,0,"Is Camera Ray")
    sunup=mulcol(morning,lowcolour,533,-5497)
    factorMorning=node("Value",411,-5049);factorMorning.name="First light";factorMorning.outputs[0].default_value=0.
    twilight=blue_gap(tc,sep,az,cloud,band,mulcol)
    bridge=mulcol(twilight,texture,1377,-7682,.086,'MIX')
    timeblend=mulcol(bridge,sunup,812,-4688,1.,'MIX');link(factorMorning,timeblend,0)
    # Outgoing solar radiance in the pixel cone is reduced for indirect paths.
    radiance=mulcol((11.61,4.892,.754),(382.,63.461,3.85),237,-2737,1.,'MIX')
    link(rays,radiance,0,'Is Camera Ray')
    sphere=mulcol(timeblend,radiance,514,-1990,1.,'MIX')
    link(sunmask,sphere,0)
    # Keyable per-view contribution. Include the corresponding reflected rim.
    factor=node('Value',413,-1533);factor.name='Low sky';factor.outputs[0].default_value=0.
    gloss=comp("MAXIMUM",(rays,'Is Camera Ray'),(rays,'Is Glossy Ray'),658,-1435)
    blend=comp("MULTIPLY",gloss,factor,905,-1419)
    mixed=mulcol(normalday,sphere,1143,-915,1.,'MIX');link(blend,mixed,0)
    bg.location=(1411,-711)
    link(mixed,bg,0)
    next(n for n in nt.nodes if n.type=='OUTPUT_WORLD').location=(1617,-711)
maritime()
