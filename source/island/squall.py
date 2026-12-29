"""Wind-sheared rain on the eastern horizon. World directions, not a photo or a camera card."""
def shower_bank():
    global nt
    nt=s.world.node_tree
    tc=next(n for n in nt.nodes if n.type=='TEX_COORD')
    bg=nt.nodes['Atmosphere']
    normal=bg.inputs[0].links[0].from_node
    # The broad grey-blue underside and the narrow rain streaks have different scales.
    def clouds(scale,y,twist):
        shear=node('Mapping',-2140,y)
        shear.inputs['Scale'].default_value=scale
        shear.inputs['Rotation'].default_value=(0.,twist,.22)
        link(tc,shear,0,'Generated')
        n=node('TexNoise',-1940,y,Scale=1.,Detail=7.,Roughness=.64,Distortion=.24)
        link(shear,n,0)
        return n
    broad=clouds((4.8,4.8,8.4),-5400,0.)
    ragged=clouds((19.,19.,68.),-5770,0.)
    streaks=clouds((72.,72.,3.5),-6190,.18)
    sep=node('SeparateXYZ',-2140,-5100);link(tc,sep,0,'Generated')
    high=comp('MULTIPLY',(sep,2),3.085,-1890,-5140)
    low=comp('MULTIPLY',broad,.585,-1700,-5450)
    curl=comp('MULTIPLY',ragged,.148,-1700,-5730)
    level=comp('ADD',comp('ADD',low,curl,-1520,-5510),high,-1310,-5360)
    sky=node('MixRGB',-747,-5310)
    mapcurve(level,sky,1,[(0.,(1.48,1.966,2.656)),(1.,(.98,1.42,2.24)),(.335,(1.11,1.57,2.38)),(.515,(.216,.389,.741)),(.622,(.414,.666,1.134)),(.81,(.763,1.093,1.749))],-1041,-5300)
    # A localised shower beneath the cloud base. Tangent drift shifts its foot westward.
    wind=node('VectorMath',-1902,-6600);wind.operation='DOT_PRODUCT'
    wind.inputs[1].default_value=(-.886,-.464,-.37);link(tc,wind,0,'Generated')
    side=comp('ADD',(wind,'Value'),.465,-1660,-6550)
    gust=comp('MULTIPLY',streaks,.053,-1610,-6190)
    fall=comp('ADD',side,comp('ADD',gust,low,-1390,-6100),-1146,-6240)
    extent=comp('MULTIPLY',0.,0.,-863,-6450)
    mapcurve(fall,extent,0,[(0.,0.),(1.,.14),(.391,.15),(.557,.457),(.701,.956),(.784,.92),(.958,.467)],-1160,-6460)
    mapcurve(level,extent,1,[(0.,1.),(1.,0.),(.417,.94),(.571,.27),(.65,.03)],-1160,-6770)
    link(extent,sky,0)
    mapcurve(streaks,sky,2,[(.31,(.327,.503,.748)),(.72,(.352,.566,.881))],-1216,-5880)
    rays=next(n for n in nt.nodes if n.type=='LIGHT_PATH')
    visible=comp('MAXIMUM',(rays,'Is Camera Ray'),(rays,'Is Glossy Ray'),-612,-5744)
    on=node('Value',-584,-6057);on.name='Rain curtain';on.outputs[0].default_value=0.
    mix=node('MixRGB',1539,-1244)
    link(comp('MULTIPLY',visible,on,-278,-5760),mix,0);link(normal,mix,1);link(sky,mix,2)
    link(mix,bg,0)
    bg.location=(1760,-725)
    next(n for n in nt.nodes if n.type=='OUTPUT_WORLD').location=(1980,-725)

def shoal_scatter():
    global nt
    nt=bpy.data.materials['Coral sand • suspended light'].node_tree
    surface=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    light=surface.inputs['Base Color'].links[0].from_node
    # Soften attenuation over sand against the dark reef heads, never the deep sea.
    c=node('MixRGB',330,-528);c.blend_type='MULTIPLY';c.inputs[0].default_value=1.
    link(light,c,1);c.inputs[2].default_value=(12.63,1.675,.582,1.)
    n=node('Value',253,-811);n.name='Shoal scatter';n.outputs[0].default_value=0.
    link(c,surface,'Emission Color');link(n,surface,'Emission Strength')
    return n.outputs[0]
shower_bank()
reef_light=shoal_scatter()
nt=s.world.node_tree
