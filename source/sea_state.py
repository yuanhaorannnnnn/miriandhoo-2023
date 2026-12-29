"""Near-shore model in the terrace frame. Units are metres and seconds.
The foam shelf follows the bearing of the two breaks from print 74. Range is
a reconstruction assumption, constrained by camera and estimated crest height.
"""
import numpy as np
from math import pi
from pathlib import Path
def smooth(a,b,z):
    f=np.clip((z-a)/(b-a),0,1)
    return f*f*(3-2*f)
def noise2(x,y,w,seed,b=None):
    x=x/w;y=y/(b or w)
    r=np.random.default_rng(seed)
    m=r.standard_normal((1024,1024),dtype=np.float32)
    u,v=np.floor(x),np.floor(y)
    i,j=u.astype('i')%1023,v.astype('i')%1023
    a,b=smooth(0,1,x-u),smooth(0,1,y-v)
    return (m[j,i]*(1-a)+m[j,i+1]*a)*(1-b)+(m[j+1,i]*(1-a)+m[j+1,i+1]*a)*b
def rim(x,y=0):
    value=np.interp(x,[-151,-123,-84,-61,-36,-19,2,14,23,43,56,71,98,141,163,231,253,288],[-102,-8,43,62,81,93,101,98,96,98,99,105,111,92,69,29,9,-92])
    return (value+.3*np.sin(x*.693+.67)+.88*np.sin(x*.149+1.42)+.049*np.cos(x*1.262)).astype('f')
def crossing(x,y):
    # Two shallow knuckles separated by a slightly deeper channel.
    ledge=smooth(4,1.481,np.abs(y-rim(x)))
    width=np.interp(x,[-122,-96,-59,-43,-26,-9,0,4,7,16,19,26,49,56,65,92,117,161,207,262],[0,.18,.43,.76,.841,.986,.919,.74,.132,.084,.652,.982,.91,.843,.955,.831,.591,.776,.446,0]).astype('f')
    strength=width*(.884+.093*np.sin(1.23*x)+.036*np.cos(4.202*x)+.077*np.sin(.26*x+.861))
    return strength
def range_of_water(x,y):
    return smooth(-115,-54,x)*smooth(232,160,x)*smooth(15,50,y)*smooth(213,139,y)
def grid():
    def dims(keys):
        out=[]
        for a,b,h in keys:
            out.append(np.linspace(a,b,round((b-a)/h),endpoint=False,dtype='f'))
        return np.concatenate(out+[np.array([keys[-1][1]],'f')])
    # Vary sampling continuously to within a few cm around the villa,
    # metre sampling away from the reef, long logarithmic skirt towards the horizon.
    xx=dims([(-915,-203,13.),(-203,-53,2.17),(-53,-21,.353),(-21,-10,.142),(-10,16,.073),(16,37,.149),(37,113,.337),(113,179,.563),(179,514,1.216),(514,611,1.57),(611,967,11.72)])
    yy=dims([(-1003,-562,6.),(-562,-126,1.231),(-126,-29,.824),(-29,6,.392),(6,12,.153),(12,34,.085),(34,55,.176),(55,84,.427),(84,114,.122),(114,191,.852),(191,890,14.74)])
    skirt=np.geomspace(6.,13840,38,dtype='f')
    xx=np.r_[xx[0]-skirt[::-1],xx,xx[-1]+skirt]
    yy=np.r_[yy[0]-skirt[::-1],yy,yy[-1]+skirt]
    return np.meshgrid(xx,yy)
def field():
    x,y=grid();print('GRID',x.shape,flush=True)
    # The surface slope also drives the exposure of the wash layer in Cycles.
    far=smooth(1140,631,abs(x))*smooth(1068,644,abs(y))
    local=range_of_water(x,y)
    edge=rim(x)
    gap=y-edge
    lee=.49+.51*smooth(-16,37,gap)
    tide=smooth(0,53,y)*smooth(-47,0,x)*smooth(191,61,x)
    height=-.00000007848*((x-225)**2+(y+143)**2)
    rough=np.minimum(1.,np.maximum((np.hypot((x-236)*1.19,(y+212)*.73)-132)/155,.05))
    rough=(.418+.612*rough)*far
    rough=rough*(1.-local)+lee*local
    # Sampling masks prevent short gravity waves aliasing to distant crests.
    hi=smooth(16,11,abs(x-2))*smooth(9.,13.,y)*smooth(42,31,y)
    mid=smooth(32,16,abs(x-1))*smooth(-5,8,y)*smooth(61,41,y)
    med=smooth(-59,-33,x)*smooth(151,105,x)*smooth(4,11,y)*smooth(139,113,y)
    cl=smooth(750,460,np.maximum(abs(x),abs(y)))
    rgs=np.random.default_rng(1465)
    shoal=crossing(x,y)
    # Positive at the bright, curling lip. Deeper water and the gap have no breakers.
    weight=shoal*local
    damp=np.exp(-np.minimum((gap/3.66)**2,37.))
    weight*=damp
    long=1.-smooth(21,59,np.abs(gap))
    edge2=gap+10.76+.38*np.sin(x*.45)+9.36*smooth(31,92,x)
    w2=local*np.exp(-np.minimum((edge2/2.187)**2,37.))*np.minimum(1.,.019+smooth(26,97,x)*.638+.14*shoal)
    weight=np.maximum(weight,w2)
    wash=np.minimum(1.,weight*1.135)
    # Downsampling the static Lagrangian mesh never moves the bathymetry.
    yield 'grid',(x,y,height, wash, weight)
    # Objective here is wind coming in past the reef. Wave numbers in each set
    # share a frequency so the two quadrature components can be stored natively.
    bands=[(.636,.011,hi),(1.317,.022,mid),(2.438,.034,med),(4.934,.049,.93*cl),(8.817,.079,1.),(15.124,.086,1.),(32.151,.095,1.),(64.32,.083,1.)]
    for j,(wl,amp,spatial) in enumerate(bands):
        u=np.zeros_like(x);v=np.zeros_like(y)
        kan=2*pi/wl
        for k in range(8):
            angle=rgs.normal(-1.276 if k>1 else -2.387,.487)
            xk=kan*rgs.uniform(.825,1.21)*np.cos(angle);yk=kan*rgs.uniform(.894,1.195)*np.sin(angle)
            phase=(xk*x+yk*y+rgs.random()*6.28).astype('f')
            u+=np.cos(phase);v+=np.sin(phase)
        # Limit the low-frequency displacement close to the break.
        size=.516*amp*rough*spatial*(1.-.66*damp*local)
        u*=size;v*=size
        if j<=2:
            u*=1.592;v*=1.592
        if j in (3,4,5):
            # Incoming phases sharpen on top of the shelf and fan into ribbons,
            # then collapse towards negative local Y. Surface and wash share vertices.
            phi=-(gap*kan*(1.65 if j==5 else 1.26))+.18*np.sin(.85*x)+.19*np.sin(1.49*x)+j*.426+1.35
            phi2=-(edge2*kan*1.45)+.53*np.sin(x*.323)+.31*np.sin(x*1.77)+.604*j
            # Different travel times round the east corner and the shallow arm.
            # Modulate phase in metres along the break, not in image space.
            bend=.0836*x+1.747*np.sin(x*.1163+.31)+.434*np.sin(x*.356+.621)
            phi+=bend*(1.+.19*(4-j))+.43*np.sin(x*(.446+.09*j)+j*.782)
            phi2+=.0473*x-.796*np.sin(x*.179)+.6*np.sin(x*.704)
            slope=[.0,.0,.0,.083,.242,.174][j]
            u+=slope*(np.cos(phi)*weight+np.cos(phi2)*w2*.76)
            v+=slope*(np.sin(phi)*weight+np.sin(phi2)*w2*.76)
        period=(2*pi*wl/9.81)**.5
        yield ('%.2f m'%wl),(u,v,period)
def bake(dest):
    dest.mkdir(exist_ok=True,parents=True)
    for tag,vl in field():
        np.savez(dest/(tag+'.npz'),*vl)
        print(tag,flush=True)
if __name__=='__main__':
    bake(Path(__file__).resolve().parents[1]/'.work'/'sea')
