"""Deterministic table pose experiments. Refine the vertical fit so the
four rods and their attached food are moved essentially as rigid sets.
The load point used by the linear solver is a proxy, not a measured mass.
"""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
from balance import Plate,Rxy,sha
def run(dish,original,refine=0,rate=.63):
    basis=dish.initial(original)
    T={j:v.copy()for j,v in basis.items()}
    scores=[];best=None;trace=[]
    for index in range(1+refine):
        M,q=dish.fit(T)
        err=[max(abs(np.linalg.svd(M[k][:3,:3],compute_uv=False)-1.))for k in range(1,5)]
        tilt=np.array(q['inclination_delta'])
        pushes=[(c['lower'],c['x'],c['y'])for c in q['support']if c['upper']==4 and c['load']>.04]
        parents=len(set(c[0]for c in pushes))
        width=max(c[1]for c in pushes)-min(c[1]for c in pushes)if pushes else 0.
        ranks=max(err)+(12-q['active'])*.1
        trace.append([index,max(err),width,parents,q['active']])
        if not best or ranks<best[0]:
            best=ranks,dict(order=dish.order[1:],in_plane=original,ranges=dish.r,original=dish.hash,
              transforms=[dish.original_space(M[j])for j in range(1,5)],fit=q,stretch=err,
              top_span_mm=width,lower_parents=parents,iteration=index)
        if max(err)<.00004:break
        for j in range(1,5):
            centre=dish.centres[j]
            prior=T[j][:3,:3]
            fixed=basis[j][:3,:3]
            target=(M[j][2,:3]@fixed.T)[:2]
            cur=(prior[2,:3]@fixed.T)[:2]
            d=cur+(target-cur)*rate
            if np.linalg.norm(d)>.5:d*=.5/np.linalg.norm(d)
            cs=math.sqrt(1.-d@d)
            turn=np.eye(3)
            turn[:2,:2]-=np.outer(d,d)/(1.+cs)
            turn[2,:2]=d;turn[:2,2]=-d;turn[2,2]=cs
            T[j][:3,:3]=turn@fixed
            T[j][:3,3]=basis[j][:3,3]+(fixed-T[j][:3,:3])@centre
    best[1]['trace']=trace
    return best[1]
def options():
    base=[(-3.,-2.,.014),(0.,-3.,.022),(-3.,-.41,.005)]
    for i in [0,1,2]:
        for d in [[6.,1.,-.059],[-1.,3.,-.185],[3.,1.,-.217],[-3.,5.,-.297],[.5,4.,-.345],[.5,4.5,.384],[.2,5.,.455]]:
            below=[list(q)for q in base]
            below[0][2]+=[0.,.015,.025][i]
            below[2][0]+=[0.,-2.,-4.][i]
            below[1][1]+=[0.,.2,.38][i]
            yield below+[d]
if __name__=='__main__':
    lib,src,out=map(lambda x:Path(x).resolve(),sys.argv[1:4]);dish=Plate(lib,src)
    out.mkdir(exist_ok=True)
    tests=list(options())
    selection=list(map(int,sys.argv[4:]))or list(range(len(tests)))
    for i in selection:
        trial=tests[i]
        target=out/(str(i)+'.json')
        assert not target.exists()
        test=run(dish,trial,0 if len(sys.argv)==4 else 12)
        test['sequence']=i
        test['scripts']={k:sha(Path(__file__).with_name(k))for k in ['balance.py','overhang.cpp','on_plate.py','settling.py']}
        target.write_text(json.dumps(test,indent=1)+'\n')
        print(i,round(max(test['stretch']),5),test['iteration'],test['fit']['active'],round(test['top_span_mm'],2),test['lower_parents'],np.round(test['fit']['z_mm'],2),flush=True)
