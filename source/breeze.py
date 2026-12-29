"""Raking view. Contrast is carried by real wave normals, not a screen mask."""
def chop():
    m=M('Open lagoon • capillary waves')
    g=Net(m,-2480,-8330,6)
    storm=weather_gate(g,'Squall • east')
    f=g.nodes['Fresnel']
    n=src(f.inputs['Normal'])
    normal=g.coord('Normal')
    # Crease between the wind ripples. Darken transmitted colour as the local
    # slope turns away from the sun. Under the squall the strongest light is to port.
    xyz=g.new('TexCoord',object=water_at).outputs['Object']
    dist=g.new('CameraData').outputs['View Distance']
    met=g.map(dist,11.,172.,.91,1.12)
    bump=g.vd(n,(.524,-.84,.172))
    r=g.map(bump,-.057,.431,.0,1.)
    nd=g.vd(n,(.815,.573,.0))
    cut=g.add(g.mul(nd,.543),g.mul(bump,.965))
    micro=g.map(cut,-.26,.231,.443,1.142)
    tone=g.mul(g.mul(micro,met),g.map(bump,.406,.684,1.,.693))
    c=g.mix((.757,.984,.976),(.842,.941,.947),storm)
    transmitted=g.mix(c,tone,g.mad(storm,.571,.264),'MULTIPLY','Windward tint')
    wire(g.nodes['Refraction BSDF'],'Color',transmitted)
    # Reduce blue bias of low cloud on reflective rays without changing weather keys.
    sky=g.nodes['Reflecting sky']
    for fc in m.node_tree.animation_data.action.fcurves:
        if 'Reflecting sky' not in fc.data_path:continue
        for key in fc.keyframe_points:
            t=key.co.x
            if 948<=t<=1024:
                key.co.y=(.844,.844,.697,1)[fc.array_index]
        fc.update()
    q=M('Coral sand • suspended light')
    f=Net(q,-2570,-6390,5)
    # A pale but low-energy multiple-scatter term under cloud cover, common to
    # the exposed shallow shelf. Seafloor alpha tends to zero offshore.
    ramp=f.attr('Seafloor','Alpha')
    z=f.split(f.coord())[2]
    light=f.nodes['Mix (Legacy).004']
    p=bsdf(q)
    g=f
    low=g.mul(g.map(z,-13.,-1.2),ramp)
    plume=g.noise(g.tc(),.361,4.51,.36)
    fill=g.mul(low,g.map(plume,.206,.801,.52,1.061))
    beam=g.mix(light.outputs[0],(.024,.019,.014),fill,'ADD')
    wire(p,'Emission Color',beam)
def enamel():
    mat=M('Pool • enamelled nosing')
    g=Net(mat,-1673,-1157,6)
    p=bsdf(mat)
    pos=g.tc()
    level=g.noise(pos,4.2,5.2,.572,.139)
    grain=g.noise(pos,174.,3.721,.758,.341)
    wire(p,0,g.ramp(g.add(g.mul(level,.7),g.mul(grain,.3)),[(.303,'cfc5a8'),(.519,'f9edd3'),(.713,'fffff6')]))
    # The sunlit edge gets fabricating seams and irregular wetting.
    mat=M('Infinity • pool')
    g=Net(mat,-2520,-9000,5)
    x,y,z=g.split(g.tc())
    storm=weather_gate(g,'Rain mark')
    vel=g.elapsed('Spilling')
    p=g.va(g.tc(),g.vs((-.0174,-.2067,.015),vel))
    no=g.noise(g.vx(p,(51.,19.,2.77)),1.,3.416,.622,.414)
    mask=g.map(y,11.752,11.988)
    deflect=g.nodes['Fresnel']
    fac=g.add(g.mul(mask,.81),g.map(g.math('ABSOLUTE',g.sub(x,.157)),.0,.32,.43,.081))
    ripple=g.bump(no,.000943,fac,src(deflect.inputs['Normal']))
    for n in (deflect,g.nodes['Glossy BSDF'],g.nodes['Refraction BSDF']):wire(n,'Normal',ripple)
chop();enamel()
