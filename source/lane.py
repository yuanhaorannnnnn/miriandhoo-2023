"""A succession of raked, compacted and leaf-covered patches on the walk.
Keep the single connected island. Refine four windows of the original grid,
arrange the ruts by actual path distance, and move old wrack onto the result.
Works on the stitched fifth-edition mesh, never on a detached road surface."""
from sea_state import noise2
use('V  /  The sand under the trees')
def lane_coords(x,y):
    # Nearest centreline point on a finite segment. Output is in metres.
    d2=np.full(x.shape,27.3,'f')
    station=np.zeros_like(x)
    lateral=np.full_like(x,5.33)
    for i in range(32,207):
        p=route3[i,:2];q=route3[i+1,:2]
        u=q-p;l=np.linalg.norm(u);u=u/l
        bounds=(np.minimum(p,q)-4.19,np.maximum(p,q)+4.19)
        ix=slice(*np.searchsorted(x[0,:],bounds[0][0:1].tolist()+bounds[1][0:1].tolist()))
        iy=slice(*np.searchsorted(y[:,0],[bounds[0][1],bounds[1][1]]))
        dx=x[iy,ix]-p[0];dy=y[iy,ix]-p[1]
        if not dx.size:continue
        t=np.clip(dx*u[0]+dy*u[1],0,l)
        dist=(dx-t*u[0])**2+(dy-t*u[1])**2
        take=dist<d2[iy,ix]
        d2[iy,ix][take]=dist[take]
        station[iy,ix][take]=stations[i]+t[take]
        lateral[iy,ix][take]=np.copysign(np.sqrt(dist[take]),(dy*u[0]-dx*u[1])[take])
    return station,lateral
def sandmark(x,y,seed):
    s,r=lane_coords(x,y)
    distance=np.abs(r)
    lane=ramp(distance,2.49,1.33)
    u=noise2(x,y,.181,640)
    v=noise2(x,y,.066,11)
    w=noise2(x,y,.437,185)
    h=noise2(x,y,.024,113)
    pressure=np.zeros(x.shape,'f')
    # High and low areas of drifts near the shade, broken rake lines.
    d=(.00264*u+.00187*v+.00101*h+.00343*w)*ramp(distance,.0,1.73)
    crest=(r+.128*np.cos(.517*s)+.022*w+.00252*u+.015*np.cos(s*2.31+r*1.43))
    d+=.00147*np.cos(crest*88.19)*ramp(w,-.442,.718)
    # A narrow twin cart trace stops before the entrance. It follows the track
    # unevenly and gradually washes out, leaving drifted edges rather than grooves.
    course=.091*np.sin(.713*s)+.027*np.cos(.984*s+2.61)+.014*u
    for side in (-1,1):
        p=(r-course-.721*side)/(1.+.123*v+.084*w)
        tread=np.exp(-(p/.081)**2)
        shoulder=np.exp(-((abs(p)-.098)/.041)**2)
        usage=ramp(.83*w+.52*u+.51*np.sin(s*.641+1.41*side),-.871,.816)
        dx=.00087*np.sin((s+.41*abs(p)+.00152*v)*122.)*tread
        d+=usage*(shoulder*.00385-tread*.0051+dx)
        pressure+=.514*usage*tread+.135*shoulder
    # Broken footprints in the better lit half of the lane. Raking and foot
    # traffic are inferred, not recorded shoe or cart measurements.
    rr=random.Random(85146+seed);U=rr.uniform
    def step(X,Y,theta,rx,ry,depth):
        ix=slice(*np.searchsorted(x[0,:],[X-.23,X+.23]))
        iy=slice(*np.searchsorted(y[:,0],[Y-.23,Y+.23]))
        q=iy,ix
        dx=x[q]-X;dy=y[q]-Y
        a=(dx*cos(theta)+dy*sin(theta))/rx
        b=(dy*cos(theta)-dx*sin(theta))/ry
        ds=(a*a+b*b)*np.clip(1.+.13*h[q]+.075*v[q],.632,1.34)
        h0=np.exp(-1.13*ds)
        d[q]+=depth*(.377*np.exp(-((ds-1.621)/.714)**2)-h0)
        pressure[q]+=h0*55*depth
    ss=s[distance<1.9];lo,hi=np.percentile(ss,[1.,97.])
    for j in range(5):
        t=U(lo,hi)
        side=U(-1.351,1.034);ds=U(.457,.762)
        for k in range(rr.randrange(5,18)):
            p=point_at(t+ds*k,side+.107*(-1)**k+.033*cos(k*1.14),.0)
            w0=point_at(t+ds*k+.352,side,0.)-point_at(t+ds*k-.23,side,0.)
            # Skip some parts; the tracks have been swept over.
            r=U(-.0011,.0122)
            if r<.0012:continue
            theta=atan2(w0.y,w0.x)+.096*(-1)**k+U(-.114,.172)
            a,b=p[:2]
            step(a,b,theta,.072,.046,r)
            if U(0,1)>.351:
                step(a-.115*cos(theta),b-.115*sin(theta),theta,.056,.039,.872*r)
    # A sharper transition where wet coral dust meets decomposing litter.
    berm=ramp(distance+.081*w,1.224,2.147)
    pressure+=berm*ramp(u*.6+w*.5,-.471,.92)*.784
    return (d*lane).astype('f'),np.clip(pressure*lane,.0,1.).astype('f'),s,r

def rect_sample(a,b,v,x,y):
    i=np.maximum(0,np.minimum(np.searchsorted(a,x)-1,len(a)-2))
    j=np.maximum(0,np.minimum(np.searchsorted(b,y)-1,len(b)-2))
    r=(x-a[i])/(a[i+1]-a[i]);t=(y-b[j])/(b[j+1]-b[j])
    return lerp(lerp(v[j,i],v[j,i+1],r),lerp(v[j+1,i],v[j+1,i+1],r),t)
lanes=[]
def underfoot():
    ground=O('Island / Beach and paths')
    orig=ground.data;p=verts_of(orig)
    X,Y,Z=p.T
    weights=np.empty((len(p),4),'f');orig.attributes['Seafloor'].data.foreach_get('color',weights.ravel())
    trace=np.empty(len(p),'f');orig.attributes['Passage'].data.foreach_get('value',trace)
    qcounts=np.empty(len(orig.polygons),'i');orig.polygons.foreach_get('loop_total',qcounts)
    assert set(np.unique(qcounts))=={3,4}
    index=np.empty(len(orig.loops),'i');orig.loops.foreach_get('vertex_index',index)
    nt=int(np.sum(qcounts==3))
    assert np.all(qcounts[-nt:]==3)
    quads=index[:-nt*3].reshape(-1,4);tris=index[-nt*3:].reshape(-1,3)
    keep=np.ones(len(p),bool)
    inserts=[]
    dimensions=[(74.85,97.1,-35.12,-25.103,853,394),(-91.22,-78.86,-22.845,-9.803,395,440),
               (-146.3,-136.28,-18.316,-10.106,397,318),(-153.178,-142.62,-42.195,-34.618,411,318)]
    for num,(x0,x1,y0,y1,nx,ny) in enumerate(dimensions):
        ids0=np.where((X>x0)&(X<x1)&(Y>y0)&(Y<y1))[0]
        a=np.unique(X[ids0]);b=np.unique(Y[ids0])
        order=np.lexsort((X[ids0],Y[ids0]))
        assert len(ids0)==len(a)*len(b),(num,len(ids0),len(a),len(b))
        src=ids0[order].reshape(len(b),len(a))
        assert np.all(X[src]==a[None,:]) and np.all(Y[src]==b[:,None]) and keep[src].all()
        keep[src[1:-1,1:-1]]=False
        xx=np.linspace(a[0]+.034,a[-1]-.034,nx,dtype='f')
        yy=np.linspace(b[0]+.034,b[-1]-.034,ny,dtype='f')
        x,y=np.meshgrid(xx,yy)
        base=rect_sample(a,b,Z[src],x,y)
        # All inserted coordinates are inside the old boundary, at the same
        # level in the perimeter band. Preserve both point attributes.
        fall=ramp(np.minimum(np.minimum(x-xx[0],xx[-1]-x),np.minimum(y-yy[0],yy[-1]-y)),.0,.594)
        dz,mark,station,side=sandmark(x,y,num)
        newz=base+dz*fall
        q=np.stack([rect_sample(a,b,col[src],x,y) for col in weights.T],-1)
        v=np.stack((x,y,newz),-1)
        lanes.append((xx,yy,newz,dz*fall))
        inserts.append((a,b,src,xx,yy,v,q,mark*fall))
    m=(np.cumsum(keep,dtype='i')-1)
    qs=[m[quads[keep[quads].all(1)]]]
    assert keep[tris].all()
    joints=[]
    def join(xx,aa,oo,nn):
        u=t=0
        while u+1<len(xx) or t+1<len(aa):
            if t+1==len(aa) or (u+1<len(xx) and xx[u+1]-aa[t]<aa[t+1]-xx[u]):
                joints.append((oo[u],oo[u+1],nn[t]));u+=1
            else:
                joints.append((oo[u],nn[t+1],nn[t]));t+=1
    n=int(keep.sum())
    for a,b,src,xx,yy,v,q,mark in inserts:
        old=m[src];new=np.arange(n,n+len(xx)*len(yy),dtype='i').reshape(len(yy),len(xx));n+=new.size
        qs.append(np.stack((new[:-1,:-1],new[:-1,1:],new[1:,1:],new[1:,:-1]),axis=-1).reshape(-1,4))
        join(a,xx,old[0,:],new[0,:])
        join(b,yy,old[:,-1],new[:,-1])
        join(-a[::-1],-xx[::-1],old[-1,::-1],new[-1,::-1])
        join(-b[::-1],-yy[::-1],old[::-1,0],new[::-1,0])
    pts=np.concatenate([p[keep]]+[k[5].reshape(-1,3)for k in inserts]).astype('f')
    qs=np.vstack(qs);joints=np.asarray(joints,dtype='i')
    t,u,w=pts[joints].transpose(1,0,2)
    assert np.all((u[:,0]-t[:,0])*(w[:,1]-t[:,1])>(u[:,1]-t[:,1])*(w[:,0]-t[:,0]))
    ts=np.vstack([m[tris],joints])
    dst=D.meshes.new('Island • dry footprints to low water')
    dst.vertices.add(len(pts));dst.vertices.foreach_set('co',pts.ravel())
    vi=np.r_[qs.ravel(),ts.ravel()].astype('i')
    sizes=np.r_[np.arange(0,qs.size,4,dtype='i'),np.arange(qs.size,vi.size,3,dtype='i')]
    dst.loops.add(vi.size);dst.loops.foreach_set('vertex_index',vi)
    dst.polygons.add(sizes.size);dst.polygons.foreach_set('loop_start',sizes)
    dst.polygons.foreach_set('use_smooth',np.ones(sizes.size,dtype=np.bool_))
    dst.materials.append(orig.materials[0]);dst.update(calc_edges=True)
    attr(dst,'Seafloor',np.vstack([weights[keep]]+[k[6].reshape(-1,4) for k in inserts]),'FLOAT_COLOR')
    attr(dst,'Passage',np.concatenate([trace[keep]]+[k[-1].ravel()for k in inserts]))
    assert len(dst.vertices)-len(dst.edges)+len(dst.polygons)==1
    print('INFO Four local paths',len(dst.vertices),len(joints),len(ts),flush=True)
    replace_mesh(ground,dst)
    # Move the stranded leaves with the surface. Preserve natural curl.
    ob=O('Coconut walk / Fallen leaves');p=verts_of(ob.data)
    assert np.allclose(np.asarray(ob.matrix_world),np.asarray(N),atol=.0001)
    for xx,yy,z,dz in lanes:
        mask=(p[:,0]>xx[0])&(p[:,0]<xx[-1])&(p[:,1]>yy[0])&(p[:,1]<yy[-1])
        q=p[mask]
        q[:,2]+=rect_sample(xx,yy,dz,q[:,0],q[:,1])
        p[mask]=q
    ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
underfoot()
