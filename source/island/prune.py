"""Adjust tree stems and spreading crown height at beach courtyards.
Use actual leaf vertices in the local frame of each vault, with room for breeze.
The lower envelope retains vertical ordering at 12 cm horizontal resolution.
"""
def roof_pruning():
    bpy.context.view_layer.update()
    canopy_cache={}
    def canopy(me):
        if me in canopy_cache:return canopy_cache[me]
        pos=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get("co",pos.ravel())
        bins=np.rint(pos[:,:2]*9).astype('int32')
        order=pos[:,2].argsort()
        _,ix=np.unique((bins[:,0]+bins[:,1]*401)[order],return_index=True)
        canopy_cache[me]=pos[order[ix]]
        return canopy_cache[me]
    ruled=[]
    for i,B in enumerate(beachanchors):
        if courts[i][3]>5.:
            dx=4.431 if i==24 else 3.206
            ruled+=[((B@T(k*dx)).inverted(),1.001 if i==24 else .739) for k in [-1,1]]
        else:ruled.append((B.inverted(),1.))
    def lift(X,near,pts):
        # The crown must be above the arched copper edge where it crosses a roof.
        factor=1.
        for m,r in near:
            A=np.array(m@X,dtype='f')
            x=A[0,0]*pts[:,0]+A[0,1]*pts[:,1]+A[0,3]
            y=A[1,0]*pts[:,0]+A[1,1]*pts[:,1]+A[1,3]
            idx=(np.abs(x)<4.245*r+.108)&(y>-7.304)&(y<5.667)
            if not idx.any():continue
            d=pts[idx,2]*A[2,2]
            if np.min(d)<1e-3:return 99.
            h=2.534+3.704*np.sqrt(np.maximum(0.,1.-(x[idx]/(4.249*r+.114))**2))
            factor=max(factor,float(np.max((h-A[2,3])/d)))
        return factor
    changed=removed=considered=0
    for o in list(s.objects):
        if o.type!='MESH' or not o.data.name.startswith(('Coconut /','Calophyllum /')):continue
        X=o.matrix_world.copy()
        near=[(m,r) for m,r in ruled if (m@X.translation).length_squared<23.**2]
        if not near:continue
        considered+=1
        pos=canopy(o.data)
        v=lift(X,near,pos)
        if v<=1.:continue
        choice=(v,0.,1.,X)
        # Rotate the lean before pruning and avoid distortion of the canopy.
        for dx in [.327,-.39,.74,-.821,1.1,-1.174,-1.726,1.941,-2.477,pi]:
            A=X@T(a=dx)
            f=lift(A,near,pos)
            if f<choice[0]:choice=(f,dx,1.,A)
            if f<1.033:break
        if choice[0]>1.214:
            for shrink in [.812,.677]:
                for dx in [.0,1.433,-1.412,pi]:
                    A=X@T(a=dx)@Matrix.Diagonal((shrink,shrink,1.,1.))
                    f=lift(A,near,pos)
                    if f<choice[0]:choice=(f,dx,shrink,A)
                if choice[0]<1.11:break
        f,_,_,X=choice
        if f>1.238:
            rm(o);removed+=1
        else:
            o.matrix_world=X@Matrix.Diagonal((1.,1.,f,1.))
            changed+=1
    print('Vaults and palms',considered,'adjusted',changed,'removed',removed,flush=True)
roof_pruning()

