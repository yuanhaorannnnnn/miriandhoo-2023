"""The side of an ulin plank is not the last pixel of the top surface.
Unwrap every cut face as well as the rolled arris in its own corner domain.
Preserve both physical length and the first scan's board-specific crop."""
def unfold():
    pieces=0;count=0
    for o in D.objects:
        if not o.name.startswith(('Jetty / Footboards','146 / Deck • open joints')):continue
        me=o.data
        st=me.attributes.get('Weather')
        if st is None:continue
        assert st.domain=='POINT'
        weights=np.empty((len(me.vertices),3),'f')
        st.data.foreach_get('vector',weights.ravel())
        picks=np.flatnonzero(weights[:,2]>.004)
        ids=picks.reshape(-1,16)
        assert np.all(np.diff(ids,axis=1)==1)
        if not len(ids):continue
        v=verts_of(me)[ids]
        part=np.full(len(weights),-1,'i');part[picks]=np.arange(len(picks))//16
        section=np.full(len(weights),-1,'i');section[picks]=np.arange(len(picks))%16
        st0=me.uv_layers.get('Saw cut')
        uv=np.zeros((len(me.loops),2),'f')
        st0.data.foreach_get("uv",uv.ravel())
        idx=np.zeros(len(uv),'i');me.loops.foreach_get("vertex_index",idx)
        old=np.zeros((len(weights),2),'f')
        old[idx]=uv
        p=part[idx];prof=section[idx]
        pmask=p>=0
        weather=weights[idx]
        # Width x length x overall depth: calculate from the actual cross-section
        # in 3D, including all posts and the spline of the curved bridge.
        width=np.linalg.norm(v[:,1]-v[:,0],axis=1)
        length=np.linalg.norm(v[:,8]-v[:,0],axis=1)
        zz=(v[:,4]+v[:,5]-v[:,0]-v[:,1])*.5
        depth=np.linalg.norm(zz,axis=1);zz/=depth[:,None]
        up=np.sum((v-v[:,[0]])*zz[:,None,:],axis=2)/depth[:,None]
        starts=np.empty(len(me.polygons),'i')
        me.polygons.foreach_get('loop_start',starts)
        counts=np.diff(np.r_[starts,len(idx)])
        pointside=prof%8
        lo=np.repeat(np.minimum.reduceat(pointside,starts),counts)
        hi=np.repeat(np.maximum.reduceat(pointside,starts),counts)
        ends=pmask&(np.repeat(counts,counts)==8)
        left=pmask&~ends&(lo==0)&(hi==7)
        right=pmask&~ends&(lo==1)&(hi==2)
        side=left|right
        assert ends.sum()==16*len(ids) and side.sum()==8*len(ids)
        t=weather[:,0].copy();l=weather[:,1].copy()
        t[left]=up[p[left],prof[left]]*.907+.041
        t[right]=.961-up[p[right],prof[right]]*.909
        l[ends]=(.52+(up[p[ends],prof[ends]]-.5)*(depth[p[ends]]/length[p[ends]])*.812)
        a0=old[ids[:,0]]
        d0=old[ids[:,1],0]-a0[:,0];d1=old[ids[:,8],1]-a0[:,1]
        uv[side,0]=a0[p[side],0]+t[side]*d0[p[side]]
        uv[ends,1]=a0[p[ends],1]+l[ends]*d1[p[ends]]
        weather[:,0]=t;weather[:,1]=l
        # When present, the second higher-resolution scan uses the same
        # end return, with its own board-specific crop and length.
        if (sea:=me.uv_layers.get('Sea grain')):
            uv1=np.empty_like(uv);sea.data.foreach_get('uv',uv1.ravel())
            old[idx]=uv1
            a0=old[ids[:,0]]
            d0=old[ids[:,1],0]-a0[:,0];d1=old[ids[:,8],1]-a0[:,1]
            uv1[side,0]=a0[p[side],0]+t[side]*d0[p[side]]
            uv1[ends,1]=a0[p[ends],1]+l[ends]*d1[p[ends]]
            sea.data.foreach_set("uv",uv1.ravel())
        st0.data.foreach_set("uv",uv.ravel())
        st.name='Weather • original point'
        attr=me.attributes.new('Weather','FLOAT_VECTOR','CORNER')
        attr.data.foreach_set('vector',weather.ravel())
        me.update()
        pieces+=len(ids)
        count+=1
    print('INFO timber side and end unwrap',pieces,count,flush=True)
unfold()
