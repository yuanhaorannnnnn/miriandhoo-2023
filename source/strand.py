"""Hawker sand. Preserve the original island and stitch a denser local patch
into the same mesh, with the same colour and moisture attributes. The finer
level carries the roots, chair marks and raking of the dry strand in relief.
"""
from sea_state import noise2
K=O('Hawker / Teak table 02').matrix_world.copy()
ground=O('Island / Beach and paths')
use('V  /  Under the two palms')
def scan_asset(name,kind):
    return pack(ROOT/'assets'/(name+'_'+kind+'_4k.jpg'),'sRGB' if kind=='diff' else 'Non-Color')
def sand_shader():
    m=M('Coral strand • wet and dry')
    p=bsdf(m);g=Net(m,-2740,-2580,6)
    att=g.attr('Seafloor','Alpha')
    relief=g.attr('Passage')
    dry=g.map(att,.116,.83)
    xy=g.tc();u,v,z=g.split(xy)
    amt=g.noise(xy,.759,5.11,.679,.416)
    coarse=g.noise(xy,4.31,4.44,.51,.661)
    orientation=g.xyz(g.vd(xy,(.716,.329,0)),g.vd(xy,(-.329,.716,0)),0)
    layers=g.vs(g.vx(xy,(-1.,.89,1.)),.69)
    drysand=g.tex(scan_asset('sand_03','diff'),orientation)
    shells=g.tex(scan_asset('coast_sand_03','diff'),layers)
    silt=g.tex(scan_asset('sand_03','disp'),orientation)
    shingle=g.tex(scan_asset('coast_sand_03','disp'),layers)
    f=g.map(g.add(g.mul(amt,.681),g.mul(coarse,.319)),.322,.633,.165,.728)
    # Macroscopic ripples change the light direction. Break up the flat albedo
    # with a finer admixture of crushed shells and coarser low-water seams.
    lum=g.vd(shells,(.26,.62,.12))
    powder=g.vd(drysand,(.35,.46,.19))
    fragments=g.ramp(lum,[(.038,.083),(.163,.407),(.258,.783),(.402,1.165),(.651,1.514)],name='Crushed shell')
    flour=g.ramp(powder,[(.023,.126),(.079,.502),(.153,.964),(.224,1.348),(.418,1.622)])
    flecks=g.mix(flour,fragments,f)
    old=g.nodes['Mix (Legacy)'].outputs[0]
    glint=g.mix(old,flecks,g.map(dry,0,1,.23,.823),'MULTIPLY')
    granular=g.mix(glint,g.mix((1.,1.,1.),(.614,.54,.491),relief),1.,'MULTIPLY')
    # Do not disturb underwater attenuation. Replace just the sand input.
    wire(g.nodes['Mix (Legacy).001'],1,granular)
    n0=g.nodes['Bump.001'].outputs[0]
    # The two normal maps have different tangent frames. Rotate their
    # horizontal components into the ground frame before attenuating by tide.
    def coarse_normal(im,coords,angle,sign):
        d=g.tex(scan_asset(im,'nor_gl'),coords)
        x0,y0,_=g.split(g.vm('SUBTRACT',g.vs(d,2.),(1.,1.,1.)))
        u=g.vs(tuple(N.to_3x3()@V((cos(angle)*sign,sin(angle)*sign,0))),x0)
        v=g.vs(tuple(N.to_3x3()@V((-sin(angle),cos(angle),0))),y0)
        return g.va(u,v)
    sand=coarse_normal('sand_03',orientation,atan2(.329,.716),1.)
    coast=coarse_normal('coast_sand_03',layers,.0,-1.)
    # Vector interpolation stays signed at grazing incidence.
    partial=g.va(g.vs(sand,g.sub(1.,f)),g.vs(coast,f))
    n0=g.vm('NORMALIZE',g.va(n0,g.vs(partial,g.mul(dry,.621))),name='Dry-sand microrelief')
    extra=g.bump(shingle,g.mul(dry,.0088),f,n0)
    extra=g.bump(silt,g.mul(dry,.012),.644,extra)
    dust=g.noise(xy,753.,1.81,.741,.067)
    wire(p,'Normal',g.bump(dust,.00079,.613,extra))
    wire(p,'Specular IOR Level',g.map(att,.014,.979,.485,.243))
    # A real ground plane receives secondary shallow caustics as the water passes.
    if 'ocean_waves' in globals():
        uv=pool_axis(g,0.)
        native=connect_field(g,ocean_waves,uv)[2]
        wire(g.nodes['Mix (Legacy).001'],2,native)
def interp(table,x,y,data):
    ax,ay=table
    i=np.maximum(0,np.minimum(np.searchsorted(ax,x)-1,len(ax)-2))
    j=np.maximum(0,np.minimum(np.searchsorted(ay,y)-1,len(ay)-2))
    a=(x-ax[i])/(ax[i+1]-ax[i]);b=(y-ay[j])/(ay[j+1]-ay[j])
    return lerp(lerp(data[j,i],data[j,i+1],a),lerp(data[j+1,i],data[j+1,i+1],a),b)
def mixture(x,y):
    v=noise2(x,y,.186,821)
    u=noise2(x,y,.071,118)
    w=noise2(x,y,.027,110)
    z=.0039*v+.0042*u+.0039*w+.0027*noise2(x,y,.0146,714)
    # Rows left by the hand rake, interrupted in the heavily walked areas.
    comb=y+.033*v+.2*np.cos(x*.318)+.147*x+.24*np.cos(y*.634)
    rake=.00146*np.cos(comb*128.)*ramp(v+.31*u,-.645,.512)
    z+=rake
    mark=np.zeros_like(z)
    def ellipse(X,Y,theta,rx,ry,depth=.021):
        col=slice(*np.searchsorted(x[0],[X-2*rx-2*ry,X+2*rx+2*ry]))
        row=slice(*np.searchsorted(y[:,0],[Y-2*rx-2*ry,Y+2*rx+2*ry]))
        q=row,col
        if x[q].size==0:return
        dx=x[q]-X;dy=y[q]-Y
        d=(((dx*cos(theta)+dy*sin(theta))/rx)**2+((dy*cos(theta)-dx*sin(theta))/ry)**2)
        d*=np.clip(1+.106*w[q],.761,1.22)
        z[q]+=depth*(.314*np.exp(-((d-1.416)/.591)**2)-np.exp(-d*1.286))
        mark[q]=np.maximum(mark[q],np.exp(-.926*d)*min(1.,depth*39))
    for X,Y,r in [(13.712,16.401,.202),(8.139,20.45,.174),(17.71,11.794,.214),(7.177,12.933,.196)]:
        d=np.hypot(x-X,y-Y)
        hump=np.exp(-d*4.28)
        z+=hump*(.052+.0111*u+.013*v)
        mark+=.943*np.exp(-d*8.21)
        for t in np.arange(18)*tau/18:
            z+=.014*hump*np.exp(-((x-X-(r+.018)*np.cos(t))**2+(y-Y-(r+.018)*np.sin(t))**2)*772)
    # A few partial tracks across the dry strand and around the two chairs.
    rng=random.Random(59);U=rng.uniform
    for X,Y,heading,count,step in [(10.01,10.906,-.213,14,.562),(14.527,15.635,-.939,11,.608),(8.06,16.524,.429,14,.592),(15.316,22.612,-1.721,11,.589),(-8.66,8.184,1.26,17,.613),(-2.938,6.572,-.48,9,.534),(-3.673,7.585,-.127,9,.596),(-6.117,7.877,-.861,7,.52)]:
        for i in range(count):
            a=heading+.096*sin(i*.811)+U(-.034,.034);r=(-1)**i*U(.066,.112)
            x0=X+i*step*sin(a)+r*cos(a);y0=Y+i*step*cos(a)-r*sin(a)
            d=U(.007,.019)
            ellipse(x0,y0,-a,.041,.067,d)
            if rng.random()<.8:ellipse(x0-.124*sin(a),y0-.124*cos(a),-a,.037,.048,d*.83)
            if rng.random()<.29:
                for toe in range(4):ellipse(x0+.056*sin(a)+(.017*toe-.028)*cos(a),y0+.062*cos(a)-(.017*toe-.028)*sin(a),-a,.011,.013,d*.533)
    for x0,y0,theta in [(10.32,18.065,-1.296),(11.232,17.392,-.062),(11.133,18.288,-.057)]:
        for side in (-1,1):
            for sg in (-1,1):
                X=x0+side*.226*cos(theta)-sg*.276*sin(theta);Y=y0+side*.226*sin(theta)+sg*.276*cos(theta)
                ellipse(X,Y,theta,.047,.061,.019)
                ellipse(X+.046*sin(theta),Y-.046*cos(theta),theta,.026,.123,.008)
    if x[0,0]<0:
        for j in (2,3):
            furniture=O('Hawker / Teak table %02d'%j)
            q=verts_of(furniture.data)
            for k in (0,8,32,40,96,104,252,260,448,456,604,612):
                pt=q[k:k+4].mean(0)
                if pt[2]>-.143:continue
                a0=U(-.331,.341)
                ellipse(pt[0],pt[1],a0,.069,.077,.0171)
                ellipse(pt[0]+(.116 if k>=448 else -.108),pt[1],a0,.147,.028,.0074)
        s0=np.hypot(x+5.16,y-7.345)
        z+=.00299*noise2(x,y,.081,229)*ramp(s0,1.621,.417)
    return z,mark.clip(0,1)
def insert():
    global beach_grid,terrain_grid
    me=ground.data
    attr0=me.color_attributes['Seafloor']
    v=verts_of(me)
    col=np.empty((len(v),4),'f');attr0.data.foreach_get('color',col.ravel())
    nx=np.argmax(np.diff(v[:,0])<0)+1
    assert len(v)%nx==0
    ny=len(v)//nx
    X=np.array(K.inverted()@ground.matrix_world,'f')
    assert np.allclose(X[:3,:3],np.diag([-1.,-1.,1.]),atol=1e-5)
    ax=X[0,3]-v[:nx,0][::-1];ay=X[1,3]-v[::nx,1][::-1]
    index=np.arange(len(v),dtype='i').reshape(ny,nx)[::-1,::-1]
    z0=v[:,2].reshape(ny,nx)[::-1,::-1]
    terrain_grid=((ax,ay),z0)
    # Preserve the old perimeter vertices. Join the new grid to it with
    # oriented triangles. The surrounding irregular spacing is left untouched.
    color0=col.reshape(ny,nx,4)[::-1,::-1]
    keep=np.ones((ny,nx),bool);mask=np.ones((ny-1,nx-1),bool)
    groups=[]
    # The two inserts have disjoint boundaries. Additional route patches may be
    # supplied in precisely the same way if the site survey calls for them.
    for bounds,size in [((6.61,19.21,8.34,24.84),(873,1127)),((-10.43,.28,5.409,11.748),(778,467))]:
        i,j=np.searchsorted(ax,bounds[:2]);k,l=np.searchsorted(ay,bounds[2:])
        a=np.linspace(ax[i]+.027,ax[j]-.027,size[0],dtype='f')
        b=np.linspace(ay[k]+.027,ay[l]-.027,size[1],dtype='f')
        x,y=np.meshgrid(a,b)
        z,mark=mixture(x,y)
        border=np.minimum(np.minimum(x-a[0],a[-1]-x),np.minimum(y-b[0],b[-1]-y))
        z=z*ramp(border,0,.266)+interp((ax,ay),x,y,z0)
        cols=np.stack([interp((ax,ay),x,y,color0[:,:,h])for h in range(4)],-1)
        pts=np.stack([X[0,3]-x,X[1,3]-y,z],-1)
        assert np.all(keep[k:l+1,i:j+1])
        keep[k+1:l,i+1:j]=False
        mask[k:l,i:j]=False
        groups.append((i,j,k,l,a,b,pts,cols,mark))
    beach_grid=[((a,b),p[:,:,2])for i,j,k,l,a,b,p,_,_ in groups]
    keep=keep[::-1,::-1].ravel()
    idx=(np.cumsum(keep,dtype='i')-1).reshape(ny,nx)[::-1,::-1]
    n=int(keep.sum())
    def quads(ind):
        return np.stack((ind[:-1,:-1],ind[:-1,1:],ind[1:,1:],ind[1:,:-1]),axis=-1)
    qs=[quads(idx)[mask]]
    tri=[]
    def stitch(xx,aa,oo,nn):
        u=t=0
        while u+1<len(xx) or t+1<len(aa):
            if t+1==len(aa) or (u+1<len(xx)and xx[u+1]-aa[t]<aa[t+1]-xx[u]):
                tri.append((oo[u],oo[u+1],nn[t]));u+=1
            else:
                tri.append((oo[u],nn[t+1],nn[t]));t+=1
    for i,j,k,l,a,b,p,_,_ in groups:
        new=np.arange(n,n+len(a)*len(b),dtype='i').reshape(len(b),len(a));n+=new.size
        qs.append(quads(new).reshape(-1,4))
        stitch(ax[i:j+1],a,idx[k,i:j+1],new[0,:])
        stitch(ay[k:l+1],b,idx[k:l+1,j],new[:,-1])
        stitch(-ax[i:j+1][::-1],-a[::-1],idx[l,i:j+1][::-1],new[-1,::-1])
        stitch(-ay[k:l+1][::-1],-b[::-1],idx[k:l+1,i][::-1],new[::-1,0])
    qs=np.concatenate(qs)
    dst=D.meshes.new('Fine coral shoreline • stitched')
    verts=np.vstack([v[keep]]+[g[6].reshape(-1,3) for g in groups]).astype('f')
    tri=np.array(tri,'i')
    a0,b0,c0=verts[tri].transpose(1,0,2)
    areas=(b0[:,0]-a0[:,0])*(c0[:,1]-a0[:,1])-(c0[:,0]-a0[:,0])*(b0[:,1]-a0[:,1])
    assert areas.min()>0
    dst.vertices.add(len(verts));dst.vertices.foreach_set('co',verts.ravel())
    flat=np.r_[qs.ravel(),tri.ravel()].astype('i')
    starts=np.r_[np.arange(0,qs.size,4,dtype='i'),np.arange(qs.size,len(flat),3,dtype='i')]
    dst.loops.add(len(flat));dst.loops.foreach_set('vertex_index',flat)
    dst.polygons.add(len(starts));dst.polygons.foreach_set('loop_start',starts)
    dst.polygons.foreach_set('use_smooth',np.ones(len(starts),dtype=bool))
    dst.materials.append(me.materials[0]);dst.update(calc_edges=True)
    attr(dst,'Seafloor',np.vstack([col[keep]]+[g[7].reshape(-1,4)for g in groups]),'FLOAT_COLOR')
    attr(dst,'Passage',np.concatenate([np.zeros(keep.sum(),'f')]+[g[8].ravel()for g in groups]))
    assert len(dst.vertices)-len(dst.edges)+len(dst.polygons)==1
    print('INFO shore triangles',len(tri),'min area',areas.min(),len(dst.vertices),flush=True)
    replace_mesh(ground,dst)
def height(x,y):
    for (ax,ay),z in beach_grid:
        if ax[0]<=x<=ax[-1] and ay[0]<=y<=ay[-1]:return float(interp((ax,ay),x,y,z))-K.translation.z
    axes,z=terrain_grid
    return float(interp(axes,x,y,z))-K.translation.z
def flexplant(o,modes):
    o.shape_key_add(name='Still air')
    p=verts_of(o.data)
    for period,direction,phase,label in modes:
        key=o.shape_key_add(name=label,from_mix=False)
        key.data.foreach_set('co',(p+direction).astype('f').ravel())
        cycle_values(key,period,phase)
insert()
sand_shader()
