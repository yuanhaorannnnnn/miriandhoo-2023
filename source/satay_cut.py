"""Reshape existing meal geometry in mm, preserving connectivity and UVs.
Use the number, stack, long shape, seared grips and garnish of the public
2024 reference as a guide, not as a record of anyone's lunch. Keep the
enameled plate and leaf fixed. Run in system Python with scipy and NumPy.
"""
import json,math,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import cKDTree
from balance import Crossings,Plate,Rxy,sha
from settling import run as settle
def digest(a):return hashlib.sha256(a.tobytes()).hexdigest()
def Rx(t):
    c,s=math.cos(t),math.sin(t)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]],dtype='f8')
def Ry(t):
    c,s=math.cos(t),math.sin(t)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]],dtype='f8')
def incline(slope):
    normal=np.r_[slope,1.];normal/=np.linalg.norm(normal)
    r=np.eye(3);r[:2,:2]-=np.outer(normal[:2],normal[:2])/(1.+normal[2])
    r[2]=normal;r[:2,2]=-normal[:2]
    return r
def lower(x,tri,keep,part,lib,limit=.275,gap=.043):
    A=tri[keep];B=tri[part]
    pts=np.unique(B)
    start=x[pts].copy()
    centre=(start.min(0)+start.max(0))*.5
    s=np.zeros(2);best=None
    for _ in range(8):
        x[pts]=(start-centre)@incline(s).T+centre
        lib.build(x,{0:A,1:B},[0,1])
        maxima=[];rhs=[]
        solution=np.array([0.,0.,-145.])
        high=None
        for k in range(39):
            out=lib.maxima(np.array([[0,0,0],solution]))
            u,v,h=out[0,1]
            if high is None:high=h+gap
            row=np.array([centre[0]-u,centre[1]-v,-1.])
            if row@solution<-h-gap+1.e-7:break
            maxima.append(row);rhs.append(-h-gap)
            lp=linprog([0,0,1],A_ub=maxima,b_ub=rhs,bounds=[(-.45,.45),(-.45,.45),(-150,150)],method='highs')
            assert lp.success
            solution=lp.x
        else:raise ValueError('support not converged')
        if not best or high<best[0]:best=(high,s.copy(),x[pts].copy())
        upd=np.clip(s+.71*solution[:2],-limit,limit)
        if max(abs(s-upd))<.00007:break
        s=upd
    z,angle,pts0=best
    pts0[:,2]+=z
    x[pts]=pts0
    return dict(range=[int(pts[0]),int(pts[-1]+1)],tilt=angle.tolist(),bottom=round(float(pts0[:,2].min()),4),top=round(float(pts0[:,2].max()),4))
def press(whole,number):
    # Use the original rod as the basis for the sequence of irregular
    # sections. Keep fibres, attached crumbs and raised peelings in place
    # relative to the nearest patch of meat as each section changes shape.
    first,last=whole[:48].reshape(4,12,3).mean(1)[::3]
    e=last-first;e/=np.linalg.norm(e)
    b=np.array([-e[1],e[0],0.]);b/=np.linalg.norm(b)
    R=np.stack([e,b,np.cross(e,b)],axis=1)
    orig=first+93.*e
    X=(whole-orig)@R
    # Flat bamboo handle, with a thin, flame-darkened neck.
    length=X[:360,0].copy()
    X[:360,0]=np.interp(length,[-141.,-136.,-103.,-95.,-93.,-81.,0.,81.],[-126.,-121.,-96.,-91.,-89.,-73.,0.,63.2])
    X[96:360,1]*=1.25
    count=[5,4,4,6][number]
    assert len(X)==360+3328*count
    roll=[-.15,.09,-.19,.23][number]
    for j in range(count):
        v=X[360+j*3328:360+(j+1)*3328]
        faces=v[:2068].reshape(47,44,3)
        old=faces.copy()
        # Preserve the sloping cuts. Broader shoulders, a yielding centre
        # and flatter cross sections join the visible chunks into a strip.
        t=np.linspace(-1.,1.,47)[:,None]
        middle=faces[:,:,1:3].mean(axis=1,keepdims=True)
        radial=faces[:,:,1:3]-middle
        smooth=radial*.69+.155*(np.roll(radial,1,1)+np.roll(radial,-1,1))
        smooth[1:-1]=smooth[1:-1]*.61+.195*(smooth[:-2]+smooth[2:])
        theta=np.arctan2(smooth[:,:,1],smooth[:,:,0])
        grain=np.cos(2.11*theta+3.62*t+number*.5)
        w=np.power(np.maximum(0,1.-t*t),.147)*(.93+.071*grain)
        if j==0:w*=np.clip((t+1.)*3.3,0.,1.)**.36
        if j+1==count:w*=np.clip((1.-t)*4.2,0.,1.)**.52
        section=np.stack([9.39*np.cos(theta),7.35*np.sin(theta)],2)*w[:,:,None]
        reshaped=.52*smooth+.51*section
        reshaped[[0,-1]]=radial[[0,-1]]
        faces[:,:,1:3]=reshaped+middle*.87
        faces[:,:,0]*=.821
        faces[:,:,1]+=.62*np.sin(.065*faces[:,:,0]+number*.98)
        faces[:,:,2]+=.39*np.sin(.164*faces[:,:,0]+j)
        lookup=cKDTree(old.reshape(-1,3))
        def cling(pic):
            centre=pic.mean(axis=1)
            dis,idx=lookup.query(centre)
            assert max(dis)<.27,(dis.min(),dis.max())
            jump=(faces-old).reshape(-1,3)[idx]
            pic+=jump[:,None,:]
        cling(v[2068:2248].reshape(-1,5,3));cling(v[2248:].reshape(-1,30,3))
    # Sit in the food's own frame; final supporting contacts are solved later.
    turning=Rxy([-.018,.013,.014,-.239][number])@Ry([.048,.069,.052,.015][number])@Rx(roll)
    whole[:]=X@turning.T+np.array([[10.25,-10.51,27.5],[14.6,11.4,27.5],[6.3,32.1,29.5],[8.5,10.85,46.0]])[number]
def sculpt(lib,raw,working):
    dish=Plate(lib,raw);surface=dish.lib
    data=np.load(raw,allow_pickle=False)
    t=data['t'];x=np.ascontiguousarray(dish.coords)
    for i in range(4):press(x[dish.sel[i+1]],i)
    support=t[:,0]<8432
    sections={}
    def fit(label,lo,hi,maxAngle=.27):
        nonlocal support
        part=(t[:,0]>=lo)&(t[:,0]<hi)
        assert part.any()and (t[part]>=lo).all()and (t[part]<hi).all()
        sections[label]=lower(x,t,support,part,surface,maxAngle)
        support=support|part
    # Tip the sauce back level. Keep the bowl and contents in register.
    bowl=x[8432:15169]
    centre=bowl[:92].mean(axis=0)
    local=(bowl-centre)@(Rxy(.413)@Rx(-.012))
    bowl[:]=local*[1.218,1.218,1.207]+[5.21,-61.,13.]
    fit('dip',8432,15169,.0)
    for j,(cx,cy,tilt)in enumerate([(-46.8,52.9,.103),(-24.5,58.8,-.136),(-2.8,59.6,.08)]):
        lo=79841+4566*j
        item=x[lo:lo+4566]
        centre=.5*(item.min(0)+item.max(0))
        u=(item-centre)@Rxy(-tilt)
        u[576:]*=[.94,.94,.933]
        u[:,2]+=np.sin(.247*u[:,0]+.122*u[:,1])*.39
        item[:]=u*[.913,.842,.769]+[cx,cy,16.]
        fit('rice'+str(j),lo,lo+4566,.38)
    for j,(cx,cy,tilt)in enumerate([(18.5,56.3,-.713),(41.4,54.4,.674),(30.4,61.2,.58)]):
        lo=93539+643*j
        item=x[lo:lo+643]
        center=.5*(item.min(0)+item.max(0))
        u=(item-center)@Rxy(tilt)
        u[:,2]*=.726+.023*u[:,1]
        item[:]=u*[.94,1.,.79]+[cx,cy,15.]
        fit('cucumber'+str(j),lo,lo+643,.22)
    for j,(cx,cy,tilt) in enumerate([(58.9,48.6,-.071),(-67.4,43.55,.346),(5.34,75.5,.57)]):
        lo=95468+216*j
        item=x[lo:lo+216]
        mid=.5*(item.min(0)+item.max(0))
        u=(item-mid)@Rxy([.68,1.59,2.5][j])@Ry(-1.25)
        u*=np.array([1.03,.784,.917])
        item[:]=u@Rxy(tilt).T+[cx,cy,17.]
        fit('shallot'+str(j),lo,lo+216,.43)
    surface.clear()
    new=data['x'].copy()
    new[8432:]=(x[8432:]@dish.rot.T+dish.origin)*.001
    assert not np.isnan(new).any()
    cooked=working/'stage.npz'
    np.savez(cooked,x=new,t=t,n=data['n'],r=data['r'],g=data['g'])
    np.savez_compressed(working/'platter.npz',positions=new)
    record=dict(generator=sha(Path(__file__)),input=dish.hash,geometry=digest(new),cache=sha(working/'platter.npz'),support=sections)
    (working/'form.json').write_text(json.dumps(record,indent=1)+'\n')
    print('GARNISH',[(k,v['bottom'],v['top'])for k,v in sections.items()],flush=True)
    return cooked
def tests():
    unchanged=[[0.,0.,0.]for _ in range(3)]
    for base in [unchanged,[[-4.,-.43,.033],[-1.7,-.291,.032],[-2.7,-1.13,-.003]],
                 [[-6.,.375,.023],[-3.,.34,.04],[-2.6,1.50,.027]],
                 [[-7.,-1.25,-.003],[-4.,-1.01,-.029],[-3.,-1.,-.046]]]:
        for arm in [[.0,.0,0.],[-1.,.41,.427],[-6.,-2.1,.1],[5.7,.77,-.082],[1.,1.3,.075]]:
            yield base+[arm]
def run(lib,raw,folder,retakes):
    if not retakes:
        folder.mkdir(parents=True,exist_ok=False)
        cooked=sculpt(lib,raw,folder)
    else:
        cooked=folder/'stage.npz'
        assert cooked.is_file()
    table=Plate(lib,cooked)
    for k,options in enumerate(tests()):
        if retakes and k not in retakes:continue
        test=settle(table,options,14 if retakes else 0)
        test['sequence']=k
        test['scripts']={name:sha(Path(__file__).with_name(name))for name in ['balance.py','settling.py','overhang.cpp','on_plate.py','satay_cut.py']}
        destination=folder/(('pose-'if retakes else 'trial-')+str(k)+'.json')
        assert not destination.exists()
        destination.write_text(json.dumps(test,indent=1)+'\n')
        print(k,round(max(test['stretch']),5),test['iteration'],test['fit']['active'],round(test['top_span_mm'],1),test['lower_parents'],np.round(test['fit']['z_mm'],2),flush=True)
    table.lib.clear()
if __name__=='__main__':run(*map(lambda p:Path(p).resolve(),sys.argv[1:4]),set(map(int,sys.argv[4:])))
