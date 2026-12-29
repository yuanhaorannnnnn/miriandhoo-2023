"""Deck, lagoon and west coast exposed as a single scene.
The world is a set of packed, synthetic-camera lighting states. No reference photo is in this graph.
"""
# azimuth is world-positive X toward Y. Light and cloud positions are artistic estimates.
looks={
 'noon':   ('kloofendal',-83.7,41.86,6.64,(1,.937,.891),.698,-.11,(1.29,1.565,1.879),1.,.035,.0),
 'lunch':('qwantani',-95.1,50.24,7.442,(1,.961,.921),.849,-.195,(.482,.913,1.714),.236,.055,.0),
 'early':  ('qwantani',-36.761,29.23,8.43,(1,.933,.866),.584,-.112,(.715,.953,1.853),.548,-.021,.0),
 'clouds': ('sunflowers',-114.6,43.2,5.7,(1,.944,.871),.87,-.167,(1.1,1.285,1.733),.546,.015,.0),
 'rainbank': ('wasteland',-81.35,32.81,6.145,(1.,.973,.927),.631,-.763,(.267,.371,.681),.027,.041,.0),
 'squall': ('wasteland',-14.,16.,.26,(.925,.965,1),.807,-.95,(.65,.886,1.311),.09,.193,.0),
 'dawn':   ('horizon',-23.236,.468,.0151,(1,.431,.154),.343,-1.126,(1.104,.787,.417),.021,.016,.916),
 'after':  ('horizon',-153.37,-1.59,.022,(1,.411,.193),.198,.036,(.936,1.061,1.156),.009,.079,1.655),
 'lights': ('dark',-156.51,-6.347,.0,(1,.324,.117),.021,2.72,(.416,.582,.844),.002,.018,.0)
}
looks['arrival']=looks['rainbank']
looks['blue']=('wasteland',-93.26,-5.1,.0,(.817,.71,.644),.197,.278,(.211,.254,.862),.128,.214,.035)

looks['shade']=looks['noon'][:6]+(.583,)+looks['noon'][7:]
looks['pass']=('kloofendal',-143.,44.,8.18,(1,.947,.897),.61,-.291,(1.05,1.41,1.92),.74,.035,.0)
looks['under']=looks['noon'][:6]+(1.626,)+looks['noon'][7:]
weatherpacks=[
  ("kloofendal",None,-34.10156),("qwantani","qwantani_morning_puresky_2k.hdr",-36.035),
  ("wasteland","wasteland_clouds_puresky_4k.hdr",-35.859),("sunflowers","sunflowers_puresky_4k.hdr",-36.123),
  ("horizon","industrial_sunset_02_puresky_4k.hdr",-35.859),("dark","kloppenheim_02_puresky_2k.hdr",-35.508)]
def skyloom():
    global nt
    nt=s.world.node_tree
    node0=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT')
    mainimage=node0.image
    nt.nodes.clear()
    tc1=node('TexCoord',-2536,0)
    mapping=node('Mapping',-2311,32);mapping.name='Bearing'
    link(tc1,mapping,0,"Generated")
    v=node("VectorMath",-2104,148);v.operation='ADD';v.name='Horizon';link(mapping,v,0)
    sky=None
    for j,(key,path,angle) in enumerate(weatherpacks):
        image0=node("TexEnvironment",-1896,791-j*304)
        image0.name='Dome / '+key
        link(v,image0,0)
        if path is None:image0.image=mainimage
        else:
            image0.image=bpy.data.images.load(str(base/'assets'/path))
            image0.image.pack()
            image0.image.filepath_raw='//'+path
        if not j:sky=image0
        else:
            selector=node("MixRGB",-1611+139*j,821-j*231)
            selector.name='Sky / '+key
            link(sky,selector,1);link(image0,selector,2)
            sky=selector
    indirect=node('VectorMath',-445,665);indirect.operation="MINIMUM";indirect.inputs[1].default_value=(5.71,6.217,7.87);link(sky,indirect,0)
    # Additional colour near the horizon for dusk. The same rim is reflected in the lagoon.
    sep=node('SeparateXYZ',-1681,-1318);link(tc1,sep,0,'Generated')
    falloff=node('MixRGB',-726,-1106);falloff.name='Light over reef';falloff.inputs[0].default_value=.0
    falloff.inputs[1].default_value=(0.,0.,0.,1)
    mapcurve(sep,falloff,2,[(.0,(5.781,1.371,.051)),(.145,(.0021,.0004,.0001)),(.043,(2.78,.582,.011))],-1141,-1106,2)
    align=node('VectorMath',-1411,-1483);align.operation='DOT_PRODUCT';link(tc1,align,0,'Generated');align.name='Last light direction'
    concentration=node('Math',-1139,-1487);concentration.operation="POWER";concentration.inputs[1].default_value=5.;link(align,concentration,0,'Value')
    concentration.use_clamp=True
    rim=node('MixRGB',-405,-1009);rim.blend_type='MULTIPLY';rim.inputs[0].default_value=.884
    link(falloff,rim,1);link(concentration,rim,2)
    indirect_rim=node('MixRGB',-156,821);indirect_rim.blend_type='ADD';indirect_rim.inputs[0].default_value=.36
    link(indirect,indirect_rim,1);link(rim,indirect_rim,2)
    chroma=node('MixRGB',-479,-88);chroma.blend_type='MULTIPLY';chroma.name='Eye response';chroma.inputs[0].default_value=1
    link(sky,chroma,1)
    haze=node('MixRGB',-226,-231);haze.blend_type='ADD';haze.name='Marine haze';link(chroma,haze,1)
    mapcurve(sep,haze,2,[(0.,(.119,.388,.901)),(.59,(.004,.087,.131))],-831,-598,2)
    visible=node('MixRGB',15,-323);visible.blend_type='ADD';visible.inputs[0].default_value=1.
    link(haze,visible,1);link(rim,visible,2)
    ray=node('LightPath',84,682)
    # A clear upper sky at lunch. At low altitude leave the marine cloud detail visible.
    clearsky=node('MixRGB',41,-695);clearsky.name='High blue';link(visible,clearsky,1)
    mapcurve(sep,clearsky,2,[(0.,(.816,1.216,2.632)),(.747,(.039,.146,.636)),(.148,(.117,.276,.998)),(.395,(.055,.211,.862))],-491,-805,2)
    blendheight=node("Math",-215,-1020);blendheight.operation="MULTIPLY"
    strengthsky=node('Value',-705,-1196);strengthsky.name='Blue hour factor';strengthsky.outputs[0].default_value=.0
    link(strengthsky,blendheight,1)
    mapcurve(sep,blendheight,0,[(.012,.0),(.181,1.),(.061,.82)],-491,-1159,2)
    link(blendheight,clearsky,0)
    # A ragged bank of fair-weather cumulus under the sunlit sea breeze.
    # It occupies a low strip of the sky and stays in world directions when panning.
    C=node('Mapping',-2644,-8317)
    link(tc1,C,0,'Generated')
    C.inputs['Scale'].default_value=(10.53,10.53,22.61)
    C.inputs['Location'].default_value=(.345,2.521,.241)
    puffs=node('TexNoise',-2428,-8300,Scale=1.,Detail=7.,Roughness=.626,Distortion=.169)
    link(C,puffs,0)
    raised=comp('MULTIPLY',(sep,2),8.8,-2155,-8083)
    height=comp('SUBTRACT',raised,.436,-1954,-8083)
    dist=comp('ABSOLUTE',height,None,-1765,-8083)
    mask=comp('SUBTRACT',puffs,comp('MULTIPLY',dist,.358,-1532,-8096),-1321,-8244)
    midday=comp('GREATER_THAN',strengthsky,.76,-1137,-8006)
    thickness=comp('MULTIPLY',midday,.0,-885,-8200)
    mapcurve(mask,thickness,1,[(.395,.0),(.546,.99),(.445,.038),(.487,.75)],-1124,-8316)
    white=comp('ADD',comp('MULTIPLY',puffs,.524,-1803,-8663),comp('MULTIPLY',raised,.534,-1589,-8613),-1344,-8593)
    fair=node('MixRGB',-337,-8250)
    link(thickness,fair,0)
    link(clearsky,fair,1)
    mapcurve(white,fair,2,[(.147,(.332,.537,1.091)),(.802,(6.27,6.991,7.586)),(.445,(.553,.777,1.436)),(.557,(1.284,1.554,2.241)),(.676,(3.679,4.137,4.932))],-714,-8543)
    choose=node('MixRGB',356,244);link(ray,choose,0,'Is Camera Ray');link(indirect_rim,choose,1);link(fair,choose,2)
    bg=node('Background',614,231);bg.name='Atmosphere';link(choose,bg,0)
    link(bg,node("OutputWorld",868,326),0)
    s.world.name="Indian Ocean / Light through the day"
skyloom()
part('skylayer')
part('squall')
# Diffuse sky bouncing on the sheltered wet deck during a passing squall.
group("146  /  Overcast reflection")
cloud_key=softbox(H,(-.114,11.42,4.583),(-.013,10.981,.0),9.63,6.511,0.,(.958,.989,1))
cloud_key.name='Cloud • top diffusion'
cloud_fill=softbox(H,(1.65,10.943,-.051),(1.643,11.068,-1.04),4.36,1.394,0.,(.599,.912,1))
cloud_fill.name='Cloud • spill into pool'
# Calibrate just the featured room. At twilight the indirect light entering
# from open water drops, while the ceiling and bedside luminaires stay warm.
room_exposures=[]
for ob in s.objects:
    if ob.type!='LIGHT' or ob.data.type=='SUN' or ob in (cloud_key,cloud_fill):continue
    x,y,z=H.inverted()@ob.matrix_world.translation
    if not (-8.27<x<8.27 and .0<y<8.442):continue
    k=.026 if z<-.477 else .13 if y>6.789 else .41 if ob.data.energy>58. else .864
    room_exposures.append((ob,ob.data.energy,tuple(ob.data.color),k))
outer_swell=[ob for ob in s.objects if ob.name.startswith("Shelf / Distant whitecaps")]
def weather(key):
    for ob in outer_swell:ob.hide_render=ob.hide_viewport=key=='squall'
    for ob,watt,c0,k in room_exposures:
        late=key in ('blue','after','lights')
        ob.data.energy=watt*(k if late else 1.)
        ob.data.color=(1.,.719,.461) if late and k>.04 else c0
    cloud_key.data.energy=868. if key=='squall' else 0.
    cloud_fill.data.energy=9.6 if key=='squall' else 0.
    small_launch.hide_render=small_launch.hide_viewport=key=='arrival'
    img,az,alt,power,sunc,skylight,expo,chroma,air,shift,ember=looks[key]
    az0=next(x[2] for x in weatherpacks if x[0]==img)
    nodes=s.world.node_tree.nodes
    for selector in nodes:
        if selector.name.startswith("Sky / "):selector.inputs[0].default_value=float(selector.name=='Sky / '+img)
    nodes['Bearing'].inputs["Rotation"].default_value[2]=radians(az0-az)
    vertical={'noon':1.176,'pass':1.13,'shade':1.176,'under':1.176,'early':.896,'clouds':.969,'arrival':.773,'rainbank':.875}.get(key,1.)
    nodes['Bearing'].inputs['Scale'].default_value=(1.,1.,vertical)
    nodes['Blue hour factor'].outputs[0].default_value=1. if key=='lunch' else .47 if key=='early' else 0.
    nodes['Rain curtain'].outputs[0].default_value=float(key=='squall')
    reef_light.default_value=float(key=='squall')
    nodes['Horizon'].inputs[1].default_value=(0,0,shift)
    nodes['Eye response'].inputs[2].default_value=(*chroma,1)
    nodes['Atmosphere'].inputs['Strength'].default_value=skylight
    nodes['Marine haze'].inputs[0].default_value=air
    nodes['Last light direction'].inputs[1].default_value=(cos(radians(az)),sin(radians(az)),.0)
    nodes['Light over reef'].inputs[0].default_value=ember
    sea_sky=bpy.data.materials['Open lagoon • capillary waves'].node_tree.nodes['Reflecting sky']
    sea_sky.inputs["Color"].default_value={'lunch':(.152,.319,.641,1.),'blue':(.246,.389,.921,1.),'arrival':(.216,.296,.428,1.),'rainbank':(.29,.33,.453,1.),'squall':(.758,.786,.779,1.),'early':(.317,.466,.684,1.),'dawn':(.469,.504,.612,1.),'after':(.527,.58,.673,1.),'lights':(.481,.574,.591,1.)}.get(key,(.296,.56,.842,1.))
    foamshader=next(n for n in spume.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    foamshader.inputs['Emission Strength'].default_value={'squall':3.26,'dawn':.486,'after':.0052}.get(key,.00172)
    s.view_settings.exposure=expo
    sun.data.energy=power
    sun.data.color=sunc
    sun.data.angle=.016 if key not in ['squall','after'] else .16
    a,b=radians(az),radians(alt)
    nodes["First light"].outputs[0].default_value=float(key=="dawn")
    nodes["Low sky"].outputs[0].default_value=1. if key=="dawn" else .984 if key=="after" else 0.
    nodes["Solar axis"].inputs[1].default_value=(cos(a)*cos(b),sin(a)*cos(b),sin(b))
    sun.rotation_euler=V((cos(a)*cos(b),sin(a)*cos(b),sin(b))).to_track_quat('Z','Y').to_euler()
    return key
weather('noon')
anglecam("83 First light",H,(-2.313,11.663,1.521),108.71,1.934,151.4,.75)
anglecam("84 After supper",loc(294,350,1.121),(.0,.0,1.459),6.31,-.482,26.977)
anglecam("85 Across the water",N,(294,113,2.86),-108.,-.726,27.94)
