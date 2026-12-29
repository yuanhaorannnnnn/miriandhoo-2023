"""Per-piece grain, edge wear, shadows at the feet and small mechanical joints."""
def orient_boards(me):
    """Each straight cut piece is a separate solid. Orient along its long axis.
    Store a floating texture domain on the mesh. The end joints keep their grain."""
    pts=verts_of(me)
    a=np.empty((len(me.edges),2),'i')
    me.edges.foreach_get('vertices',a.ravel())
    groups=np.arange(len(pts))
    while True:
        parent=groups.copy()
        little=np.minimum(groups[a[:,0]],groups[a[:,1]])
        np.minimum.at(groups,a[:,0],little);np.minimum.at(groups,a[:,1],little)
        groups=groups[groups]
        if np.array_equal(groups,parent):break
    order=np.argsort(groups)
    cuts=np.flatnonzero(np.diff(groups[order]))+1
    rng=np.random.default_rng(sum(ord(c)for c in me.name)+14601)
    result=np.zeros((len(pts),3),'f')
    for part in np.split(order,cuts):
        if len(part)<6:continue
        p=pts[part].astype('d');p-=p.mean(0)
        if np.ptp(p,axis=0).max()<.074:continue
        eig,ax=np.linalg.eigh(p.T@p)
        tx=p@ax[:,2]
        # Wrap once round each rectangular board instead of projecting the knots
        # across every perpendicular member. The twist is extremely shallow.
        ty=p@ax[:,1];tz=p@ax[:,0]
        flip=1 if rng.random()>.42 else -1
        t=ty+tz*.679+tx*.012
        result[part]=np.stack((t*rng.uniform(1.18,1.663)+rng.random(),tx*flip*rng.uniform(.696,1.11)+rng.random(),tz+.075*rng.random()),1)
    attr(me,'Grain axis',result,'FLOAT_VECTOR')
