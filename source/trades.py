"""At breakfast the sky reflects more strongly in a choppier ocean,
obscuring some of the coral below. The small sheltered basin stays clear."""
def trade_wind():
    world=s.world.node_tree
    rise=world.nodes['Morning break'].outputs[0]
    f=world.animation_data.action.fcurves.find(rise.path_from_id('default_value'))
    def timegate(g):return keyed(g.new('Value','Early breeze').outputs[0],[(key.co[0],key.co[1])for key in f.keyframe_points])
    m=M('Open lagoon • capillary waves');g=Net(m,-2633,-11853,6)
    on=timegate(g)
    nt=g.nodes
    n=src(nt['Fresnel'].inputs['Normal'])
    swell=g.new('TexCoord',object=O('Tidal origin')).outputs['Object']
    p=g.va(swell,g.vs((.104,-.549,.014),g.elapsed('Over the shoal')))
    gust=g.noise(g.vx(p,(.156,.513,.079)),.97,4.71,.566,.349)
    wind=g.mul(on,g.map(gust,.24,.753,.21,.716))
    x,y,z=g.split(n)
    new=g.vm('NORMALIZE',g.xyz(x,y,g.math('DIVIDE',z,g.add(1.,wind))))
    for node in ('Fresnel','Reflecting sky','Refraction BSDF'):wire(nt[node],'Normal',new)
    refl=nt['Reflecting sky'];ref=nt['Refraction BSDF']
    rough=src(refl.inputs['Roughness'])
    wire(refl,'Roughness',g.add(rough,g.mul(on,.018)))
    # The air-water interface loses some of its bottom return through the long path.
    angle=g.math('ABSOLUTE',g.vd(g.coord('Incoming'),(0.,0.,1.)))
    low=g.mul(g.map(angle,.0,.64,1.,.0),on)
    wire(ref,'Color',g.mix(src(ref.inputs['Color']),(.34,.426,.469),low,'MULTIPLY'))
    m=M('Infinity • pool');g=Net(m,-330,-11430,5)
    on=timegate(g)
    x,y,z=g.split(g.tc())
    # A patch of skylight scatters from the pool lining between the columns.
    weight=g.mul(on,g.mul(g.map(x,.05,.681),g.map(y,11.929,11.794)))
    glow=g.new('Emission','Diffuse caustic return')
    wire(glow,'Color',(.019,.118,.142));wire(glow,'Strength',g.mul(weight,.753))
    mx=g.new('AddShader')
    aim=g.nodes['Mix Shader.001']
    wire(mx,0,src(aim.inputs[1]));wire(mx,1,glow.outputs[0])
    wire(aim,1,mx.outputs[0])
    m.cycles.emission_sampling='NONE'
trade_wind()
