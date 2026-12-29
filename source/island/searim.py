"""Discontinuous offshore whitecaps and their trailing lace. Positions
and sea state are inferred, the azimuth is set by the long-lens sunrise view.
"""
group('Indian Ocean  /  Outer break')
def shorebreak():
    localwind=H@T(0.,0.,-H.translation.z)
    for j,(centre,depth,half,size) in enumerate([
        (-55.,142.,36.1,1.031),(-48.,164.,34.7,.671),(-37.,126.,24.3,.729),(-29.8,182.,19.4,.624),
        (28.3,156.,45.,.784),(96.,117.,27.,.721),(-117.,75.,54.,.86)]):
        # Horizontal runs of thin white water, without a rigid boundary.
        u=np.linspace(-half,half,621,dtype='f')
        t=np.linspace(-1.33,1.,17,dtype='f')
        at,r=np.meshgrid(u,t)
        x=centre+at
        swell=values(x,r,12.7,213+j)
        choppy=values(x,r,2.436,633+j)
        grain0=values(x,r,.288,81+j)
        chop=values(x,r,.173,1113+j)
        weight=ss(-.61,.458,swell+.537*choppy+.14*grain0+.126*chop)
        if j==0:weight=np.maximum(weight,.67*ss(17.,3.,abs(at-8.897)))
        taper=ss(half,half*.741,abs(at))
        ridge=np.exp(-((r+.047)/(.34+.132*choppy))**2)
        foam=ss(.0,.447,weight*ridge)*(.164+.836*weight)*taper
        foam*=np.maximum(.251,.827+.237*chop+.201*grain0)
        y=depth+.21*at-.0011*at*at+1.89*swell+choppy*.34+grain0*.104+size*r*1.537
        h=(weight*ridge*(.483+.134*grain0+.099*chop)+.167*foam)*size*taper-.014+.047*choppy
        h=.642*h+.041*grain0+.018*chop
        rgba=np.ones((*h.shape,4),dtype='f')
        rgba[:,:,:3]=(.762*foam)[:,:,None]
        o=numeric_surface("Shelf / Distant whitecaps %02d"%(j+1),localwind,x,y,h,spume,rgba)
        o.visible_shadow=False
        o.shape_key_add(name="Offshore")
        for k,direction0 in enumerate((1,-1)):
            key=o.shape_key_add(name="Lift" if k else "Lee")
            co=np.stack((x,y+direction0*(.47+.3*swell),h+(.066+.192*foam)*np.sin(x*.746+j+direction0*.523)),axis=2)
            key.data.foreach_set('co',co.astype('f').ravel())
            periodic(key,98+7*j,k*pi/2.)
shorebreak()
