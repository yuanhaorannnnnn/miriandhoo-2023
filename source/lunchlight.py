"""Hard tropical sun. Use the existing weather track to vary only lunch.
The highlighted table sits between the palms. Warmer sand stays in direct
sunlight while the face of the table is shaded by the white parasol.
"""
def noon_keys():
    world=s.world.node_tree;n=world.nodes
    a=world.animation_data.action
    t=n['Blue hour factor'].outputs[0].path_from_id('default_value')
    gate=a.fcurves.find(t)
    def lunch(fr):return gate.evaluate(fr)>.995
    sun=O('Sun')
    az,alt=radians(-97.16),radians(52.47)
    aim=V((cos(az)*cos(alt),sin(az)*cos(alt),sin(alt)))
    tilt=aim.to_track_quat('Z','Y').to_euler()
    def patch(action,path,values):
        for f in action.fcurves:
            if f.data_path!=path:continue
            for v in f.keyframe_points:
                if lunch(v.co.x):v.co.y=values[f.array_index]
            f.update()
    def change(node,slot,values):patch(a,n[node].inputs[slot].path_from_id('default_value'),values)
    patch(sun.animation_data.action,'rotation_euler',tilt)
    for k,v in [('energy',(9.42,)),('angle',(.00896,)),('color',(1.,.971,.899))]:
        patch(sun.data.animation_data.action,k,v)
    change('Atmosphere','Strength',(.489,))
    change('Bearing','Rotation',(0,0,radians(-36.035)-az))
    change('Solar axis',1,tuple(aim))
    change('Eye response',2,(.465,.961,1.891,1.))
    change('Marine haze',0,(.077,))
    # The sun is above the visible sky window. Use a vertical scatter
    # gradient with an actual strip of cloud in place of the original repeated puffs.
    g=Net(s.world,-433,2817,6)
    on=g.map(n['Blue hour factor'].outputs[0],.51,.99)
    d=g.tc('Generated');u,v,h=g.split(d)
    look=g.math('MAXIMUM',g.new('LightPath').outputs['Is Camera Ray'],g.new('LightPath').outputs['Is Glossy Ray'])
    base=g.ramp(h,[(0.,(.916,1.816,3.871)),(.047,(.218,1.517,7.228)),(.128,(.021,1.185,5.681)),(.293,(.052,.529,3.389)),(.678,(.057,.296,1.851)),(1.,(.044,.235,1.201))],'Convective haze','EASE')
    sky=g.new('TexEnvironment',image=n['Dome / kloofendal'].image)
    # Directly sample the existing packed sea-level cloud field, including wisps.
    bearing=g.new('VectorRotate',rotation_type='Z_AXIS')
    wire(bearing,0,d);wire(bearing,'Angle',az*-1.+radians(-34.102))
    coords=g.va(g.vx(bearing.outputs[0],(1.,1.,2.447)),(0,0,.107))
    wire(sky,0,coords)
    rgb=sky.outputs[0]
    gray=g.vd(rgb,(.2126,.7152,.0722))
    cloud=g.mul(g.map(h,.193,.054),g.map(gray,.41,1.214))
    chroma=g.mix(base,g.mix(rgb,(1.363,1.522,2.36),1.,'MULTIPLY'),cloud)
    bg=n['Atmosphere']
    wire(bg,0,g.mix(src(bg.inputs[0]),chroma,g.mul(look,on),name='White umbrella sky'))
    ocean=M('Open lagoon • capillary waves')
    patch(ocean.node_tree.animation_data.action,ocean.node_tree.nodes['Reflecting sky'].inputs['Color'].path_from_id('default_value'),(.039,.077,.116,1))
noon_keys()
