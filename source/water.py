"""Shared, animated, metric slope fields for air/water and the receiving floor.
Broad heave remains native geometry. Wind texture works in world coordinates.
Five directional patches for the open shelf, three much gentler ones in the pool.
The actual angular light field and view vector determine the highlights.
"""
defs=json.loads((ROOT/'assets/spectra.json').read_text())
use('V  /  Indian Ocean')
water_at=obj('Tidal origin • axes in metres',None)
water_at.matrix_world=H0
water_at.empty_display_size=.12
def weather_gate(g,label='Overcast'):
    n=g.new('Value',label)
    ref=s.world.node_tree.nodes["Rain curtain"].outputs[0]
    tree=ref.id_data
    fc=tree.animation_data.action.fcurves.find(ref.path_from_id('default_value'))
    return keyed(n.outputs[0],[(p.co[0],p.co[1]) for p in fc.keyframe_points])
def field(pool):
    t=D.node_groups.new('Capillary rays • '+('146' if pool else 'barrier reef'),'ShaderNodeTree')
    for n in ('East slope','North slope','Irradiance','Chop'):
        t.interface.new_socket(name=n,in_out='OUTPUT',socket_type='NodeSocketFloat')
    t.interface.new_socket(name='Local metres',in_out='INPUT',socket_type='NodeSocketVector')
    g=Net(t,-2300,0,9)
    v=t.nodes.new('NodeGroupInput');v.location=(-2900,120);xy=v.outputs[0]
    out=t.nodes.new('NodeGroupOutput');out.location=(780,-1350)
    clocks=g.elapsed('Phase • seconds',0.,1.)
    layers=('coping','return','fingers') if pool else ('lee','shelf','prism','wind','film')
    weights=(.84,.76,.63) if pool else (.821,1.015,.976,.481,.247)
    # Move each component with its phase velocity, with a weak slower cross wind.
    phases=[]
    for i,(key,wt) in enumerate(zip(layers,weights)):
        g.start(-2240,-430-i*810,2)
        d=defs[key]
        theta=d['heading'];vel=d['velocity']
        drift=g.vs((-vel*cos(theta),-vel*sin(theta),0),clocks,name=key+' • transport')
        pos=g.vs(g.va(xy,drift),1/d['width'])
        im=pack(ROOT/'assets'/('water_'+key+'.png'),label='∂x ∂y / E   '+key)
        sample=g.tex(im,pos,key+' / '+str(d['width'])+' m')
        # XY gradients in island-local coordinates, Z is folded light.
        grad=g.vs(g.va(sample,(-.5,-.5,0)),d['inv_gain']*wt)
        caustic=g.vd(sample,(0,0,1/.163))
        phases.append((grad,caustic))
    g.start(-1170,-80,7)
    slopes=phases[0][0]
    ir=g.mul(phases[0][1],.37)
    for i,(grad,focus) in enumerate(phases[1:]):
        slopes=g.va(slopes,grad)
        if i==0:ir=g.add(ir,g.mul(focus,.45))
        elif i==1:ir=g.add(ir,g.mul(focus,.18))
    # Rotate gradient from the shared wave coordinate system into world axes.
    u,v,_=g.split(slopes)
    x0,y0=H[0][0],H[1][0]
    u1=g.mad(u,x0,g.mul(v,-y0))
    v1=g.mad(u,y0,g.mul(v,x0))
    facing=g.math('ABSOLUTE',g.vd(phases[0][0],(.828,-.56,0.)))
    for n,a0 in enumerate((u1,v1,ir,facing)):wire(out,n,a0)
    return t
ocean_waves=field(False);basin_waves=field(True)
def connect_field(g,t,mapping=None):
    if mapping is None:
        ref=g.new('TexCoord',object=water_at)
        mapping=ref.outputs['Object']
    n=g.nt.nodes.new('ShaderNodeGroup')
    n.node_tree=t;n.width=206
    n.location=(g.x+(g.i//g.rows)*g.step,g.y-(g.i%g.rows)*408)
    g.i+=1
    wire(n,0,mapping)
    return n.outputs
def normalise_water(m,pool=False):
    g=Net(m,-2184,-2056,6)
    n=g.nodes
    normal=g.coord('Normal')
    flip=g.mad(g.coord('Backfacing'),2,-1)
    u,v,e,peak=connect_field(g,basin_waves if pool else ocean_waves)
    if pool:
        scale=g.map(weather_gate(g),0,1,.69,.581)
    else:
        storm=weather_gate(g)
        pos=g.coord('Position')
        shift=g.vs((.4,-.57,0),g.elapsed('Moving gusts'))
        current=g.va(pos,shift)
        breeze=g.noise(g.vx(current,(.261,.078,.1)),1.,3.3,.67,.174)
        patch=g.map(breeze,.26,.717,.536,1.334)
        scale=g.mul(patch,g.map(storm,0,1,.723,1.045))
    normal=g.vm('NORMALIZE',g.va(normal,g.vs(g.xyz(u,v,0),g.mul(flip,scale))),name='One normal • reflection and transmission')
    refl=n['Glossy BSDF' if pool else 'Reflecting sky']
    refr=n['Refraction BSDF'];fres=n['Fresnel']
    for shader in [refl,refr,fres]:wire(shader,'Normal',normal)
    if pool:
        wire(refr,'Color',(.621,.923,.956));wire(refr,'Roughness',.005)
        wire(refl,'Color',(.967,.99,1.));wire(refl,'Roughness',.011)
    else:
        wire(refr,'Color',(.725,.972,.995));wire(refr,'Roughness',.0076)
        wire(refl,'Roughness',g.map(g.new('CameraData').outputs['View Distance'],0,1850,.012,.084,'LINEAR','Distant mean slope'))
    # Remove the four unused turbulent bump chains together with their F-curves.
    old=[z for z in n if z.type in ('BUMP','TEX_NOISE') and 'Moving' not in z.label and z.location.y>-1900]
    for z in old:
        if z.type=='BUMP' or z.name.startswith('Noise Texture') and not any(o.is_linked for o in z.outputs):n.remove(z)
    return normal
normalise_water(M('Open lagoon • capillary waves'))
normalise_water(M('Infinity • pool'),True)
def pool_axis(g,level):
    # The caustic patches were projected at normal incidence. To first order
    # displace their centre in the refracted direction of the authored sun.
    sun=s.world.node_tree.nodes['Solar axis'].inputs[1]
    act=s.world.node_tree.animation_data.action
    fcs=[act.fcurves.find(sun.path_from_id('default_value'),index=j)for j in range(3)]
    xy=g.new('TexCoord',object=water_at).outputs['Object']
    uv=g.new('VectorMath','Refracted axis',operation='SCALE')
    def axis(fr):
        local=H.to_3x3().inverted()@V([f.evaluate(fr)for f in fcs])
        proj=V((local.x,local.y,0))/sqrt(max(.5,1.333**2-local.x**2-local.y**2))
        return proj
    keyed(uv.inputs[0],[(pt.co[0],axis(pt.co[0]))for pt in fcs[0].keyframe_points])
    dist=g.sub(level,g.split(xy)[2])
    wire(uv,3,dist)
    return g.va(xy,uv.outputs[0])
def bed_light(m,pool,base,amount):
    g=Net(m,-2100,-3240,5)
    uv=pool_axis(g,2.177 if pool else 0)
    caustic=connect_field(g,basin_waves if pool else ocean_waves,uv)[2]
    mask=g.map(weather_gate(g),.0,1.,amount,.022)
    light=g.mix(base,caustic,mask,'MULTIPLY','Linked refracted sunlight')
    return light
def bed():
    m=M('Coral sand • suspended light');n=m.node_tree.nodes
    lit=bed_light(m,False,n['Mix (Legacy).001'].outputs[0],.366)
    wire(n['Mix (Legacy).003'],2,lit)
    g=Net(m,100,-1544,4)
    # Preserve amber rubble and turquoise coral sand rather than a uniform green bed.
    seafloor=n['Mix (Legacy).003'].outputs[0]
    n['Mix (Legacy).004'].inputs[2].default_value=(14.31,1.398,.848,1)
    m=M('Aquamarine • shadow');n=m.node_tree.nodes
    wire(bsdf(m),0,bed_light(m,True,n['Color Ramp'].outputs[0],.64))
bed()
# The reef has no useful radiant flux for area-light sampling. Keep emission
# on visible ray paths without building millions of candidate mesh emitters.
for name in ('Open lagoon • capillary waves','Coral sand • suspended light','Wash / bubbles'):
    M(name).cycles.emission_sampling='NONE'
