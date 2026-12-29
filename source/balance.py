"""Fit four sets of vertices into a gravity-facing stack, in local mm.
Pass the path to the compiled overhang.so, on_plate.py export, and new JSON.
Only the four groups change. Do not use a physical solver to deform the table.
"""
from pathlib import Path
import json,sys,hashlib,time,math
import ctypes as C
import numpy as np
from scipy.optimize import linprog
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def Rxy(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
I=np.eye(3)
class Crossings:
    def __init__(self,so):
        self.dll=lib=C.CDLL(str(so))
        v,d,i=C.c_void_p,C.c_double,C.c_int
        for name,ret,args in [('panel',v,[i,v,v]),('intersections',v,[v,v]),('count',i,[v]),
                              ('drop_panel',None,[v]),('drop_cross',None,[v]),('extreme',d,[v,d,d,v])]:
            f=getattr(lib,name);f.argtypes=args;f.restype=ret
        self.pairs={}
    def build(self,xyz,tri,order):
        assert xyz.dtype=='f8' and xyz.flags.c_contiguous
        self.clear()
        surfaces={}
        for k in order:
            t=tri[k];assert t.dtype=='i'and t.flags.c_contiguous
            surfaces[k]=self.dll.panel(len(t),xyz.ctypes.data,t.ctypes.data)
        for i,d in enumerate(order):
            for b in order[i+1:]:
                link=self.dll.intersections(surfaces[d],surfaces[b])
                if self.dll.count(link):self.pairs[d,b]=link
                else:self.dll.drop_cross(link)
        for t in surfaces.values():self.dll.drop_panel(t)
    def clear(self):
        for k in self.pairs.values():self.dll.drop_cross(k)
        self.pairs.clear()
    def maxima(self,v):
        data={}
        a=np.empty(3,dtype='f8')
        for (i,j),h in self.pairs.items():
            slope=v[i]-v[j]
            self.dll.extreme(h,slope[0],slope[1],a.ctypes.data)
            data[i,j]=a.copy()
        return data

class Plate:
    def __init__(self,so,path):
        self.lib=Crossings(so)
        p=np.load(path,allow_pickle=False)
        x,t,n,r,g=[p[k]for k in ('x','t','n','r','g')]
        assert x.shape==(96116,3) and t.shape==(171682,3)
        self.hash=hashlib.sha256(x.tobytes()).hexdigest()
        self.r=[int(k)for k in r]
        self.origin=np.array([257.,-13.,-1.04])
        self.rot=Rxy(np.pi/2+.037+.424)
        self.coords=(x.astype('f8')*1000-self.origin)@self.rot
        self.sel=[slice(i,j)for i,j in zip(self.r,self.r[1:])]
        self.centres=[np.zeros(3)]
        self.tri={k:np.ascontiguousarray(t[(g==k)|((k==0)&(g==5))],dtype='i')for k in range(5)}
        for k in range(1,5):
            points=np.unique(t[(g==k)&(n=='Grilled chicken')])
            self.centres.append(self.coords[points].mean(axis=0))
        self.centres=np.array(self.centres)
        self.order=[0,1,2,3,4]
    def initial(self,changes):
        transforms={0:np.eye(4)}
        for j,(dx,dy,yaw)in enumerate(changes,1):
            p=self.centres[j]
            M=np.eye(4);M[:3,:3]=Rxy(yaw)
            M[:3,3]=p+[dx,dy,0]-M[:3,:3]@p
            transforms[j]=M
        return transforms
    def apply(self,transforms):
        points=self.coords.copy()
        centres=self.centres.copy()
        for j,M in transforms.items():
            s=self.sel[j]
            points[s]=points[s]@M[:3,:3].T+M[:3,3]
            centres[j]=centres[j]@M[:3,:3].T+M[:3,3]
        return points,centres
    def fit(self,transforms,gap=.039):
        x,c=self.apply(transforms)
        self.lib.build(x,self.tri,self.order)
        # Contact elevations are affine in two inclinations and the
        # vertical translation at the mean of the food vertices.
        # A cutting-plane solve: add the worst residual for each pair.
        A=[];B=[];record=[]
        v=np.zeros((5,3));v[1:,2]=-40.
        objective=np.tile([0.,0.,1.],4)
        for it in range(70):
            up=self.lib.maxima(v)
            advanced=False
            for (i,j),(u,w,z)in up.items():
                row=np.zeros((5,3))
                row[i]=[u-c[i,0],w-c[i,1],1.]
                row[j]=[c[j,0]-u,c[j,1]-w,-1.]
                bias=-gap-z
                if np.sum(row*v)>bias+1.e-6:
                    A.append(row[1:].ravel());B.append(bias);record.append((i,j,u,w))
                    advanced=True
            if not advanced:break
            result=linprog(objective,A_ub=np.array(A),b_ub=np.array(B),
                      bounds=[(-.225,.225),(-.415,.415),(-56.,55.)]*4,method='highs',
                      options={'primal_feasibility_tolerance':1.e-9,'dual_feasibility_tolerance':1.e-9})
            assert result.success,result.message
            v[1:]=result.x.reshape(4,3)
        else:raise ValueError('LP did not converge')
        placements={0:np.eye(4)}
        for j in range(1,5):
            M=np.eye(4)
            M[2,:2]=v[j,:2];M[2,3]=v[j,2]-v[j,:2]@c[j,:2]
            placements[j]=M@transforms[j]
        support=[]
        for k,l in enumerate(result.ineqlin.marginals):
            if l< -1.e-6:
                i,j,u,w=record[k]
                support.append(dict(lower=i,upper=j,x=float(u),y=float(w),load=float(-l)))
        return placements,dict(inclination_delta=v[1:,:2].tolist(),shift_mm=v[1:,2].tolist(),z_mm=(c[1:,2]+v[1:,2]).tolist(),support=support,iterations=it,
                     gap_mm=gap,active=int(len(support)),extreme_tests={str(k):self.lib.dll.count(link)for k,link in self.lib.pairs.items()})
    def original_space(self,M):
        U=np.eye(4)
        U[:3,:3]=self.rot;U[:3,3]=self.origin
        A=U@M@np.linalg.inv(U)
        A[:3,3]*=.001
        return A.tolist()
    def trial(self,settings):
        T=self.initial(settings)
        P,stats=self.fit(T)
        return dict(order=self.order[1:],in_plane=settings,ranges=self.r,original=self.hash,
            transforms=[self.original_space(P[j])for j in range(1,5)],fit=stats)
if __name__=='__main__':
    lib,input_path,out=map(lambda f:Path(f).resolve(),sys.argv[1:4])
    dish=Plate(lib,input_path)
    cases=[[(0.,0.,0.)]*4,
           [(0.,-2.,.014),(-1.,-2.,.019),(-2.,.0,.01),(0.,-1.,-.017)],
           [(-3.,-2.,.014),(0.,-3.,.022),(-3.,-.41,.005),(6.,1.,-.059)],
           [(-4.,-1.57,.009),(-3.,-3.61,.018),(-3.,-.49,.021),(8.,-1.,-.104)]]
    all_results=[]
    for trial in cases:
        then=time.monotonic()
        result=dish.trial(trial)
        all_results.append(result)
        v=result['fit']
        print('case',len(all_results)-1,'time',round(time.monotonic()-then,2),'z',np.round(v['z_mm'],2),'tilt',np.round(v['inclination_delta'],3).ravel(),flush=True)
        print('supports',[(u['lower'],u['upper'],round(u['x'],1),round(u['y'],2),round(u['load'],3))for u in v['support']],flush=True)
    assert not out.exists()
    out.write_text(json.dumps(all_results,indent=1)+'\n')
