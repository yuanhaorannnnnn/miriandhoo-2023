"""Balance cloud luminance against the fixed-exposure print. The oil-grey
water over the reef and the pool have distinct optical paths."""
def cloud_open():
    for lamp,ratio in [('Cloud • spill into pool',23.77),('Cloud • top diffusion',.934)]:
        curve=O(lamp).data.animation_data.action.fcurves.find('energy')
        for k in curve.keyframe_points:
            if 948<=k.co.x<=1024 or 16438<=k.co.x<16722:
                print('INFO overcast bounce',lamp,list(k.co),flush=True)
                k.co.y*=ratio
        curve.update()
    # Move the area source that stands in for scattered light with the
    # water surface. It was inside the old pool but above the new one.
    O('Cloud • spill into pool').location+=H.to_3x3()@V((.0,-.42,-.087))
    g=Net(s.world,-2170,-11635,6);n=g.nodes
    tex=n['Stratus and rain'].outputs[0]
    targets=[l.to_socket for l in tex.links]
    top=g.vd(g.tc('Generated'),(0.,0.,1.))
    c=g.map(top,.027,.179)
    factor=g.mix((.968,.98,1.),(1.033,1.069,1.095),c)
    # The lower sky is slightly lifted by glancing light in sea spray.
    # The same angular falloff is visible in the reflected rays.
    horizon=g.map(top,.087,.009)
    tint=g.mix(factor,(1.272,1.355,1.471),horizon)
    coords=src(tex.node.inputs[0])
    blur=None
    for du in [-.0097,-.0041,.0041,.0097]:
        t0=g.tex(tex.node.image,g.va(coords,(du,.0,.0)))
        t0.node.extension='EXTEND'
        blur=t0 if blur is None else g.va(blur,t0)
    sky=g.mix(tex,g.vs(blur,.25),g.mul(g.map(top,.066,.018),.65))
    value=g.vx(sky,tint)
    for inp in targets:setval(inp,value)
    spin=n['Current aloft']
    curve=s.world.node_tree.animation_data.action.fcurves.find(spin.inputs['Angle'].path_from_id('default_value'))
    for k in curve.keyframe_points:k.co.y+=.126
    curve.update()
    # Sheltered by the coping. Reduce only short chop on the pool side.
    g=Net(M('Infinity • pool'),-2400,-19200,5)
    n=g.nodes
    normal=src(n['Fresnel'].inputs['Normal'])
    key=n['Rain at the pool'].outputs[0]
    a,b,c=g.split(normal)
    x,y,z=g.split(g.tc())
    weight=g.mul(key,g.map(y,10.386,11.482))
    peak=g.mad(weight,-.581,1.)
    altered=g.vm('NORMALIZE',g.xyz(g.mul(a,peak),g.mul(b,peak),c))
    for name in ('Refraction BSDF','Glossy BSDF','Fresnel'):wire(n[name],'Normal',altered)
cloud_open()
