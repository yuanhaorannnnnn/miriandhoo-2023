"""Storm light entering the environment through a measured bearing.
Nonlinear angular sampling, centred on the rain squall. Direction only,
shared by the sky, the glints and contact lighting. No reference image.
"""
def overcast():
    world=s.world
    g=Net(world,-2535,-10300,5)
    bg=g.nodes['Atmosphere']
    prev=src(bg.inputs['Color']).node
    # Recover the ordinary (non-squall) sky.
    normal=src(prev.inputs[1])
    on=g.nodes['Rain curtain'].outputs[0]
    d=g.tc('Generated')
    # Drift the distant shelf as one sky, slow enough for a multi-km horizon.
    spin=g.new('VectorRotate','Current aloft',rotation_type='Z_AXIS')
    wire(spin,0,d)
    clock_value(spin.inputs['Angle'],.0,.000627,986)
    d=spin.outputs['Vector']
    forward=(.529,-.8486,0)
    side=(forward[1],-forward[0],0.)
    az=g.math('ARCTAN2',g.vd(d,side),g.vd(d,forward))
    zz=g.vd(d,(0,0,1.))
    u=g.mad(g.math('ARCTANGENT',g.mul(az,2.57)),.5/atan(pi*2.57),.5)
    v=g.mad(g.math('ARCTANGENT',g.mul(g.math('MAXIMUM',zz,.00125),5.15)),1./(.994*atan(5.15)),-.003018,clamp=True)
    im=pack(ROOT/'assets'/'shelf.exr','Linear Rec.709','Passing rain • directional environment')
    tex=g.tex(im,g.xyz(u,v,0),'Stratus and rain')
    tex.node.extension='EXTEND'
    # Full radiance for eye and reflection. Preserve part of the former
    # hemispheric diffuse energy in the sheltered room.
    lightpath=g.new('LightPath')
    sun=g.mix(tex,normal,g.mul(lightpath.outputs['Is Diffuse Ray'],.38))
    wire(bg,'Color',g.mix(normal,sun,on,name='Passing squall / light over the reef'))
overcast()
