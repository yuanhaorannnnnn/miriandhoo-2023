"""Support solver shared by the produce stand and the lunch setting."""
def place_on_surface():
    """Collect the new geometry, then slide along -Z against real triangles.
    Stops on both sets of vertices (underside vs support and support vs underside).
    """
    top=[]
    def anchor():
        return len(verts),len(faces)
    def settle(mark,move=True,put=True,gap=.000013,exact=False):
        i,j=mark
        if exact:
            # Keep the triangulation used by both the contact solver and the
            # renderer. A nonplanar calyx can otherwise choose another diagonal.
            tri=[];mt=[];sm=[]
            for face,m0,s0 in zip(faces[j:],ids[j:],smooth[j:]):
                for l in range(1,len(face)-1):
                    tri.append((face[0],face[l],face[l+1]));mt.append(m0);sm.append(s0)
            faces[j:]=tri;ids[j:]=mt;smooth[j:]=sm
        a=np.asarray(verts[i:],dtype='f')
        faces0=[tuple(b-i for b in f) for f in faces[j:]]
        def geom():return KitchenBVH.FromPolygons(a,faces0)
        if move:
            lower=a.min(axis=0);upper=a.max(axis=0)
            mesh=geom();lift=-1.
            for lo,hi,t,b in top:
                if np.any(hi[:2]<lower[:2]) or np.any(lo[:2]>upper[:2]):continue
                for u,v,tree,pos in [(a,b,t,True),(b,a,mesh,False)]:
                    p=u[np.all((u[:,:2]>=v[:,:2].min(0))&(u[:,:2]<=v[:,:2].max(0)),axis=1)]
                    z0,d=(.32,-1) if pos else (-.1,1)
                    for x,y,z in p:
                        pt=tree.ray_cast((x,y,z0),(0.,0.,d))[0]
                        if pt is not None:
                            lift=max(lift,(pt.z-z) if pos else (z-pt.z))
            assert lift>-.3, mark
            a[:,2]+=lift+gap
            if exact:
                # Vertex casts miss edge-edge extrema. Resolve overlap with
                # bisection along gravity before accepting each new piece.
                nearby=[t for lo,hi,t,b in top if not(np.any(hi[:2]<lower[:2]) or np.any(lo[:2]>upper[:2]))]
                def crosses(dz):
                    q=a.copy();q[:,2]+=dz
                    bvh=KitchenBVH.FromPolygons(q,faces0,all_triangles=True)
                    return any(bvh.overlap(t)for t in nearby)
                if crosses(0.):
                    x0=.0; x1=.00025
                    while crosses(x1):
                        x1*=2
                        assert x1<.094
                    for _ in range(11):
                        trial=(x0+x1)*.5
                        if crosses(trial):x0=trial
                        else:x1=trial
                    a[:,2]+=x1+.000024
            verts[i:]=a.tolist()
        if put:top.append((a.min(0),a.max(0),geom(),a))
    return anchor,settle

