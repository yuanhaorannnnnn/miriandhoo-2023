"""Soft light. A well-used linen wrap over one back rail, in chair coordinates.
All edges and folds travel with the fabric. No strand crosses the back rail."""
def cloth_shader(title,shade,light,stripe,loops=False):
    m=basic(title,light,.702,Sheen_Weight=.237,Sheen_Roughness=.681,Specular_IOR_Level=.249)
    n=Net(m,-2407,806,7)
    uv=n.attr('Woven','Vector')
    x,y,w=n.split(uv)
    f=n.noise(n.vx(uv,(38,7.37,1.)),1.,6.41,.622,.174)
    weave=n.noise(n.vx(uv,(174.,318.,.212)),1.,2.617,.588,.32)
    close=n.noise(n.vx(uv,(945.,739.,.35)),1.,2.13,.582,.158)
    w1=n.math('SINE',n.mad(x,5312.,n.mul(f,1.463)))
    w2=n.math('COSINE',n.mad(y,4619.,n.mul(weave,1.74)))
    h=n.add(n.mul(weave,.2933),n.add(n.mul(close,.613),n.mul(n.mul(w1,w2),.1877)))
    g=n.add(n.mul(h,.663),n.mul(f,.337))
    pigment=n.mix(shade,light,n.map(g,.119,.77))
    if stripe:
        near=n.math('MINIMUM',y,n.sub(1.,y))
        sel=n.ramp(near,[(0,0),(.011,0),(.013,1.),(.016,1.),(.017,0),(.0285,0),(.029,1),(.043,1),(.044,0),
            (.048,0),(.049,.72),(.051,.71),(.052,0),(.074,0),(.075,.611),(.076,.612),(.077,0),(.09,0)])
        s2=n.math('MINIMUM',x,n.sub(.31,x))
        sel=n.math('MAXIMUM',sel,n.map(n.math('ABSOLUTE',n.sub(s2,.007)),.00054,.00127,.79,0))
        pigment=n.mix(pigment,n.mix(stripe,pigment,n.mul(h,.331)),sel)
    p=bsdf(m)
    wire(p,0,pigment)
    wire(p,'Normal',n.bump(h,.000684 if loops else .00038,.649,n.bump(f,.00346,.45)))
    wire(p,'Sheen Weight',n.map(h,.218,.859,.326,.155))
    return m

