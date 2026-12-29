"""Arc length coordinates for a continuous sand strip on the actual island.
No camera input. Use the longest closed section of the terrain at a selected
elevation. Short rings around pools and other depressions are not shore.
Local metres, positive second axis toward land. No change in topology.
"""
from pathlib import Path
import numpy as np
import sys,math,hashlib
def rim(x,t,z=1.248):
    n=len(x)
    mask=x[:,2]<z
    keys=[]
    for i in range(0,len(t),262144):
        tri=t[i:i+262144]
        lo=mask[tri]
        tri=tri[~lo.all(1)&lo.any(1)]
        if not len(tri):continue
        pairs=np.stack([tri,tri[:,[1,2,0]]],axis=-1)
        pairs=pairs[mask[pairs[:,:,0]]!=mask[pairs[:,:,1]]]
        ur=np.sort(pairs.astype('i8'),1)
        keys.append((ur[:,0]*n+ur[:,1]).reshape(-1,2))
    tags,mapping,hits=np.unique(np.concatenate(keys).ravel(),return_inverse=True,return_counts=True)
    assert np.all(hits==2),(hits.min(),hits.max())
    v=x[tags//n];u=x[tags%n]
    pos=v[:,:2]+(u[:,:2]-v[:,:2])*((z-v[:,2])/(u[:,2]-v[:,2]))[:,None]
    edges=mapping.reshape(-1,2)
    ring=np.r_[edges,edges[:,::-1]]
    adj=ring[np.argsort(ring[:,0]),1].reshape(-1,2)
    seen=np.zeros(len(tags),bool)
    chains=[]
    for start in range(len(tags)):
        if seen[start]:continue
        curr=start;prev=-1;this=[]
        while not seen[curr]:
            seen[curr]=True;this.append(curr)
            left,right=adj[curr]
            prev,curr=curr,int(left if left!=prev else right)
        assert curr==start
        chain=pos[this]
        area=.5*np.sum(chain[:,0]*np.roll(chain[:,1],-1)-chain[:,1]*np.roll(chain[:,0],-1))
        chains.append((abs(area),chain if area>0 else chain[::-1]))
    area,curve=max(chains,key=lambda v:v[0])
    assert area>28000.
    # Leave an unmarked seam under the shore access, not an interpolated
    # jump from the last metre to the first metre.
    j=np.argmin(np.sum((curve-[-168.,52.])**2,axis=1))
    curve=np.roll(curve,-j,0)
    def uniform(c):
        flat=np.vstack((c,c[0]));d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(flat,axis=0),axis=1))]
        sample=np.linspace(0,d[-1],round(d[-1]/.17),endpoint=False)
        return np.stack([np.interp(sample,d,e)for e in flat.T],axis=1),float(d[-1])
    path,length=uniform(curve)
    weights=np.exp(-.5*(np.arange(-57,58)*.17/2.37)**2)
    path=sum(w*np.roll(path,j-57,axis=0)for j,w in enumerate(weights/weights.sum()))
    path,length=uniform(path)
    return path,length,dict(crossings=len(pos),loops=len(chains),picked=len(curve),area_m2=round(float(area),2),elevation_m=z,
                            spacing_m=length/len(path),perimeter_m=length)
def coverage(x,t,data):
    # Conservative domain of the shader, allowing for interpolation and
    # the 0.978 ramp on valid points. Even at a transition to null space a
    # triangle must not read a long stretch of texture in a few millimetres.
    keep=[]
    for i in range(0,len(t),262144):
        tri=t[i:i+262144]
        tri=tri[np.any(data[tri,2]>.5,axis=1)]
        if not len(tri):continue
        rows=data[tri]
        valid=rows[:,:,2]>.5
        r=rows[:,:,1]
        low=np.min(np.where(valid,r,np.inf),axis=1)
        high=np.max(np.where(valid,r,-np.inf),axis=1)
        eligible=(np.max(x[tri,0],axis=1)>-143.001)&(np.max(x[tri,2],axis=1)>-.062)
        eligible&=(low<4.831/.978)&(high>-4.831/.978)
        if eligible.any():keep.append(tri[eligible])
    part=np.concatenate(keep)
    full=np.all(data[part,2]>.5,axis=1)
    q=part[full]
    def det(v):
        a=v[:,1]-v[:,0];b=v[:,2]-v[:,0]
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    area=det(x[q,:2]);written=det(data[q,:2].astype('d'))
    assert np.min(np.abs(area))>1.e-9
    jac=written/area
    return dict(triangles=len(part),border=int(np.sum(~full)),reversed=int(np.sum(jac<=0)),
                projected_area_m2=round(float(np.sum(np.abs(area))*.5),6),
                area_ratios=np.percentile(jac,[0,1,50,99,100]).round(7).tolist())

def coordinates(x,t):
    from mathutils.kdtree import KDTree
    path,length,stats=rim(x,t)
    kd=KDTree(len(path))
    for j,p in enumerate(path):kd.insert((p[0],p[1],0.),j)
    kd.balance()
    # Index only beach cells at most 7 m from the curve, not the entire
    # dense forest and the hand-refined indoor surfaces.
    cells=np.zeros((177,177),bool)
    for i,j in np.unique(np.floor(path/4).astype(int),axis=0)+88:
        cells[i-2:i+3,j-2:j+3]=True
    data=np.zeros_like(x,dtype='f')
    for i in range(0,len(x),262144):
        v=x[i:i+262144]
        key=np.floor(v[:,:2]*.25).astype('i')+88
        take=np.flatnonzero(cells[key[:,0],key[:,1]]&(v[:,2]>-.59))
        if not len(take):continue
        points=v[take,:2]
        best=np.array([kd.find((u,w,0.))[1]for u,w in points])
        left=path[best-1];right=path[(best+1)%len(path)];step=length/len(path)
        tangent=right-left
        tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        dot=points-path[best]
        w=tangent[:,0]*dot[:,1]-tangent[:,1]*dot[:,0]
        # First Newton correction for position along a curved coast. The
        # projected distance of a metre on an offset ribbon is 1 - k*r.
        # A plain projection into the nearest tangent can invert small faces.
        second=(right+left-2.*path[best])/(step*step)
        turn=tangent[:,0]*second[:,1]-tangent[:,1]*second[:,0]
        u=best*step+(tangent*dot).sum(1)/np.maximum(.5,1.-turn*w)
        # Pad the 4.83m shader domain with coordinates on both sides.
        valid=(u>2.)&(u<length-2.)&(np.abs(w)<6.15)
        data[take[valid]+i]=np.stack([u[valid],w[valid],np.ones(valid.sum())],1)
    stats.update(vertices=len(x),active=int(np.count_nonzero(data[:,2])),attribute_sha=hashlib.sha256(data.tobytes()).hexdigest())
    stats['mapping']=coverage(x,t,data)
    assert stats['mapping']['border']==stats['mapping']['reversed']==0,stats['mapping']
    return data,stats,path
def extract(obj):
    me=obj.data
    xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
    tri=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',tri.ravel())
    m=np.array(obj.matrix_world)
    return xyz@m[:3,:3].T+m[:3,3],tri
if __name__=='__main__':
    import bpy
    inp=np.load(sys.argv[1])
    X=inp['x']
    data,d,p=coordinates(X,inp['t'])
    print('COAST',d,flush=True)
    np.savez(sys.argv[2],vertex=data,chain=p)
    for line in [-4.,-3.,-2.,-1.,0.,1.,2.,3.,4.]:
        local=(abs(data[:,1]-line)<.1)&(data[:,2]>.9)
        print(line,int(local.sum()),np.round(np.percentile(X[local,2],[10,25,50,75,90]),3))
