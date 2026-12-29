"""Near high water. Distinguish the saltwater reflections from the pool.
The white water now comes from the refracting surface itself. Drop the seven
legacy floating crest meshes. There should be one active breaker line."""
def sheltered():
    for o in list(D.objects):
        if o.name.startswith('Shelf / Distant whitecaps'):drop(o)
    g=Net(M('Infinity • pool'),-2310,-11890,7)
    n=g.nodes
    overcast=n['Rain at the pool'].outputs[0]
    x,y,z=g.split(g.tc())
    shallow=g.map(y,11.758,11.936)
    stair=g.map(x,.019,.871)
    clear=g.mul(g.sub(1.,overcast),g.mul(stair,g.sub(1.,shallow)))
    t=n['Refraction BSDF']
    # Shallow pool seen from the tray. Keep the colour and brightness of
    # the ladder end. Turquoise lining has a larger effect at the deep end.
    wire(t,'Color',g.mix(src(t.inputs['Color']),(.445,.967,.798),clear))
    t=n['Transparent BSDF']
    wire(t,'Color',g.mix(src(t.inputs['Color']),(.816,.977,.912),clear))
    t=n['Glossy BSDF']
    wire(t,'Color',g.mix(src(t.inputs['Color']),(.741,.865,.719),clear))
    t=n['Mix Shader']
    wire(t,0,g.mul(src(t.inputs[0]),g.mad(clear,-.28,1.)))
    g=Net(M('Aquamarine • shadow'),-3176,-4627,6)
    light=g.nodes['Linked refracted sunlight']
    wire(light,0,g.mul(src(light.inputs[0]),.417))
    wire(light,1,g.mix(src(light.inputs[1]),(.044,.251,.294),.545))
sheltered()
