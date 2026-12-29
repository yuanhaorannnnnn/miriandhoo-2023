def meniscus():
    m=M('Infinity • pool')
    g=Net(m,-780,-6180,6)
    coords=g.tc()
    x,y,z=g.split(coords)
    # A water film rolling over pale enamel is only a few mm deep.
    wet=g.map(y,11.798,11.936)
    wire(g.nodes['Refraction BSDF'],'Color',g.mix((.428,.868,.903),(.996,.982,.949),wet))
    wire(g.nodes['Transparent BSDF'],'Color',g.mix((.758,.939,.957),(.992,.988,.984),wet))
    # Looser side of the threshold. Lower transmission where the sky glances
    # across the water. Keep true 1.333 refraction for the step and rail.
    fres=g.nodes['Fresnel'].outputs[0]
    st=weather_gate(g,'Rain at the pool')
    spec=g.map(fres,.019,.69,.023,.849,'LINEAR')
    mask=g.mul(g.sub(1.,wet),st)
    spec=g.mul(g.math('POWER',fres,.686),mask)
    smooth=g.mad(g.sub(1.,mask),fres,spec)
    wire(g.nodes['Mix Shader'],0,smooth)
    q=bsdf(M('Pool • enamelled nosing'))
    wire(q,'Base Color',(.972,.917,.759))
    # Water running over the edge and a few millimetres of capillary rise.
    o=O('146 / Ripple • infinity')
    keys=o.data.shape_keys
    for key in list(keys.key_blocks):
        v=np.empty((len(key.data),3),'f');key.data.foreach_get('co',v.ravel())
        x,y,z=v.T
        d=np.sqrt((x-.148)**2+(y-11.415)**2)
        z[:]=-.023+(z+.023)*ramp(y,11.988,11.761)
        z+=.0036*np.exp(-np.maximum(0,d-.014)*69.)+.0023*np.exp(-(x+.645)*56.)
        key.data.foreach_set('co',v.ravel())
        if key==keys.reference_key:o.data.vertices.foreach_set('co',v.ravel())
    o.data.update()
meniscus()
