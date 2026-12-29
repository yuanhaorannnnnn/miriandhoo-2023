"""Relief and compaction for a strip of sand, in metres. A is not visible
photography. Samples in three continuous strips of 52.4288 m by 3.6864 m.
R controls the normal perturbation, G is compaction, B is deposited grit.
A seed is frozen to keep consecutive frames in register.
"""
import sys,math,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
def generate(dst):
    assert not dst.exists()
    rng=np.random.default_rng(7312997)
    s=.0064;w,h=8192,576
    field=np.zeros((h*3,w,3),'f')
    field[:,:,0]=.5
    def neighbourhood(i,u,v,r,phi):
        # Image origin for the shader is at lower left, so flip on writing.
        x=u/s;y=h*.5+v/s
        a,b=max(0,int(x-r/s)),max(0,int(y-r/s))
        e,f=min(w,int(x+r/s+2)),min(h,int(y+r/s+2))
        if f<=b or e<=a:return None
        xx=(np.arange(a,e)[None,:]+.5-x)*s
        yy=(np.arange(b,f)[:,None]+.5-y)*s
        c,d=math.cos(phi),math.sin(phi)
        return field[h*i+b:h*i+f,a:e],c*xx+d*yy,c*yy-d*xx
    def foot(i,x,y,heading,size,side,k,sandal):
        item=neighbourhood(i,x,y,.23,heading)
        if item is None:return
        tile,a,b=item;a/=size;b*=side/size
        a+=.0021*np.sin(127*b+13*a)+.00091*rng.normal(size=a.shape)
        b+=.0018*np.sin(73*a+19*b)+.00064*rng.normal(size=a.shape)
        def form(x,y,r,t,rotation=0.):
            c,d=math.cos(rotation),math.sin(rotation)
            A=a-x;B=b-y
            return np.sqrt(((A*c+B*d)/r)**2+((B*c-A*d)/t)**2)
        if sandal:
            edge=np.minimum.reduce([form(-.078,.002,.066,.039),form(.054,-.003,.093,.053,-.047),form(-.025,.001,.085,.04)])
            indentation=.56*np.clip((1.1-edge)*5,0,1)*(.7+.26*np.sin(291*a-45*b)+.21*np.cos(112*b+20*a))
        else:
            heel=form(-.079,.001,.054,.032)
            ball=form(.045,-.002,.049,.047,-.252)
            arch=form(-.008,.019,.071,.021,.075)
            toes=np.minimum.reduce([form(.111,-.037,.0198,.014,-.125),form(.11,-.011,.0167,.0101),
                form(.105,.0108,.0138,.0093),form(.096,.029,.0129,.0086),form(.083,.043,.0099,.0072)])
            edge=np.minimum.reduce([heel,ball,arch,toes])
            heelpressure=rng.uniform(.68,1.)
            indentation=np.maximum.reduce([amt*np.clip(1.-d*d,0,1)**power for d,amt,power in
              [(heel,heelpressure,.75),(ball,1.,.67),(arch,.474,1.2),(toes,.48,.92)]])
        rim=np.exp(-((edge-1.083)/.223)**2)*(.72+.27*np.cos(111*b-45*a))
        slip=form(-.114,.0,.081,.031,.19)
        loose=np.exp(-((slip-1)/.25)**2)
        loss=.85+.12*np.sin(46*a+11*b+rng.uniform(-3,3))+.07*rng.normal(size=tile.shape[:2])
        depth=(.32*indentation-.116*rim-.053*loose)*k*loss
        tile[:,:,0]-=depth
        tile[:,:,1]=np.maximum(tile[:,:,1],np.maximum(.0,indentation-.14*rim)*k*1.19)
    counts=[]
    for i in range(3):
        n=0
        # Short wanderings with two distinct strides. Portions of the older
        # path have been erased by later steps and by blowing dry sand.
        for j in range(3):
            u=rng.uniform(.6,4.6)
            amp=rng.uniform(.053,.29)
            freq=rng.uniform(.122,.365)
            phase=rng.uniform(-2,3)
            row=[-.57,.464,1.22][j]+rng.uniform(-.32,.21)
            stride=rng.uniform(.616,.705) if j!=1 else rng.uniform(.541,.608)
            sandal=(i==1 and j==0)or(i==0 and j==2)
            direction=(-1 if j==2 else 1)
            size=[1.,.912,1.052][j]
            until=rng.uniform(28.,49.)if j==2 else 51.8
            if j==2:u+=rng.uniform(8.,19.)
            side=direction
            while u<until:
                v=row+amp*np.sin(freq*u+phase)+.084*np.cos(.593*u+phase)
                angle=amp*freq*np.cos(freq*u+phase)-.0498*np.sin(.593*u+phase)
                wet=.53+.31*np.sin(.414*u+j+i)+.25*np.cos(.251*u+phase)
                k=np.clip(wet,.029,1.)*rng.uniform(.54,1.12)*(.55 if j==2 else .96)
                if rng.random()<.099:k*=.18
                angle+=side*.092*direction+rng.normal(0,.067)+(math.pi if direction<0 else 0)
                foot(i,u,v+side*rng.uniform(.059,.10),angle,size*rng.uniform(.976,1.026),side*direction,k,sandal)
                u+=stride+rng.normal(0,.031);side*=-1;n+=1
        counts.append(n)
        for j in range(64):
            x=rng.uniform(.3,52.);y=rng.uniform(-1.58,1.58)
            for k in range(rng.integers(4,25)):
                X=x+rng.normal(0,.218);Y=y+rng.normal(0,.041)
                item=neighbourhood(i,X,Y,.074,rng.uniform(-1.1,1.1))
                if item is None:continue
                tile,a,b=item
                d=(a/rng.uniform(.003,.035))**2+(b/rng.uniform(.0017,.0095))**2
                shell=np.exp(-d)*rng.uniform(.3,1.)
                tile[:,:,2]+=shell;tile[:,:,0]+=.13*shell
    dst.parent.mkdir(parents=True,exist_ok=True)
    pic=np.clip(np.rint(field[::-1]*255),0,255).astype('uint8')
    print('TRACKS',counts,pic.shape,np.count_nonzero(pic[:,:,1]),flush=True)
    Image.fromarray(pic).save(dst,compress_level=8)
    print('SOURCE',dst.name,hashlib.sha256(dst.read_bytes()).hexdigest())
if __name__=='__main__':generate(Path(sys.argv[1]))
