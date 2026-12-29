"""Fair sky for horizontal and steeper viewing angles. Daylight and its
clouds are evaluated in a common sun-relative coordinate system."""
def fair_sky():
    g=Net(s.world,1094,-2743,7)
    n=g.nodes;tree=g.nt
    bg=n['Atmosphere'];prev=src(bg.inputs['Color'])
    eye=g.new('LightPath')
    sun=n['Solar axis'].inputs[1]
    act=tree.animation_data.action
    fcs=[act.fcurves.find(sun.path_from_id('default_value'),index=j)for j in range(3)]
    bright=act.fcurves.find(n['Blue hour factor'].outputs[0].path_from_id('default_value'))
    power=O('Sun').data.animation_data.action.fcurves.find('energy')
    marks=[p.co[0]for p in fcs[0].keyframe_points]
    direction=lambda t:tuple(f.evaluate(t)for f in fcs)
    early=lambda t:abs(bright.evaluate(t)-.47)<.01
    level=lambda t:(1. if early(t) else .0 if bright.evaluate(t)>.8 else .71 if power.evaluate(t)>6.1 else .0)
    print('INFO clear sky',[(round(t),level(t))for t in marks],flush=True)
    # These four channels are independent of the camera's position.
    on=keyed(g.new('Value','Fair-weather filling').outputs[0],[(t,level(t))for t in marks])
    morning=keyed(g.new('Value','Morning break').outputs[0],[(t,float(early(t)))for t in marks])
    wall=g.new('VectorMath','Solar direction for the sky',operation='NORMALIZE')
    keyed(wall.inputs[0],[(t,direction(t))for t in marks])
    sun=wall.outputs[0]
    # The sun, the largest peaks of scattered light and the thinner clouds
    # share a line of sight; individual filaments drift slowly.
    d=g.tc('Generated');x,y,z=g.split(d);u,v,w=g.split(sun)
    c=g.vd(sun,d)
    dx=g.sub(g.mul(v,x),g.mul(u,y))
    dy=g.add(g.mul(u,x),g.mul(v,y))
    a=g.math('ARCTAN2',dx,dy)
    coast=g.mad(a,1./tau,.5)
    t=g.elapsed('Scud • seconds',0.,.0001241)
    h=g.mul(g.math('ARCTANGENT',g.mul(g.math('MAXIMUM',z,.00193),6.34)),1./atan(6.34))
    values=g.tex(pack(ROOT/'assets'/'bright.exr','Non-Color','Fair weather • upper air, direct and scattered'),g.xyz(g.add(coast,t),g.mul(h,1.21,clamp=True),0.))
    alpha,scattered,silver=g.split(values)
    toward=g.vd(d,(0.,0.,1.))
    # Multiple-scatter marine sky. The glaze is thickest straight into the sun.
    def brightband(points,name):
        # Keep spline interpolation in the normalized range on all render devices.
        smooth=g.ramp(z,[(x,tuple(k/8 for k in rgb))for x,rgb in points],name,'B_SPLINE')
        return g.vs(smooth,8.)
    morning_gradient=brightband([(0.,(1.941,2.348,2.715)),(.031,(1.362,1.687,2.774)),(.071,(.629,1.217,2.695)),(.127,(.326,.881,2.477)),(.294,(.086,.447,1.897)),(.548,(.064,.265,1.218)),(.81,(.051,.183,.79)),(1.,(.04,.137,.623))],'Maritime air • morning')
    noon_gradient=brightband([(0.,(1.59,2.328,3.541)),(.036,(.786,1.673,3.587)),(.146,(.098,.815,3.542)),(.335,(.055,.437,2.537)),(.567,(.047,.29,1.341)),(1.,(.031,.161,.886))],'Maritime air • high sun')
    gradient=g.mix(noon_gradient,morning_gradient,morning)
    vis=g.math('MAXIMUM',g.sub(1.,c),.00001)
    fwd=g.math('POWER',g.mad(vis,4.833,.064),-1.34)
    scattering=g.mul(fwd,g.mad(morning,.056,.042))
    sky=g.va(gradient,g.vs((1.021,.966,.968),scattering))
    haze=g.mul(g.map(z,.017,.146,.22,.77),g.mad(morning,-.47,1.))
    blue=g.vs((.941,1.221,1.749),g.mul(scattered,1.197))
    oranges=g.vs((2.273,2.347,2.317),g.mul(silver,g.mad(fwd,.167,1.)))
    source=g.va(blue,oranges)
    alpha1=g.mul(haze,alpha,clamp=True)
    veil=g.va(g.vs(sky,g.sub(1.,alpha1)),g.vs(source,haze))
    # Analytic 0.53 degree sun and narrow aureole. The directional lamp
    # carries the direct light. Mirror paths receive the bright aureole.
    halo=g.mul(g.math('POWER',g.mad(vis,612.,1.),-1.25),26.1)
    disk=g.map(vis,.000007,.0000127,1.,0.)
    core=g.add(g.mul(disk,1470.),halo)
    light=g.mul(g.sub(1.,alpha1),core)
    glow=g.va(veil,g.vs((1.,.948,.832),light))
    # Avoid sampling the solar core twice in diffuse illumination.
    non_diffuse=g.math('MAXIMUM',eye.outputs['Is Camera Ray'],eye.outputs['Is Glossy Ray'])
    glint=g.mix(veil,glow,non_diffuse)
    mask=g.mul(on,g.mad(non_diffuse,.781,.219))
    wire(bg,0,g.mix(prev,glint,mask,name='Low clouds in fair motion'))
    # Reduce distracting mirror wash where the observer looks across the shelf.
    ocean=M('Open lagoon • capillary waves')
    texture=ocean.node_tree;node=texture.nodes['Reflecting sky']
    for fc in texture.animation_data.action.fcurves:
        if fc.data_path!=node.inputs[0].path_from_id('default_value'):continue
        for pt in fc.keyframe_points:
            if early(pt.co.x):pt.co.y=(.339,.373,.437,1.)[fc.array_index]
        fc.update()
fair_sky()
