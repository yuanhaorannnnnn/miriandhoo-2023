"""A sheet turned down on one side. Creases run from pressure points
into the undisturbed stripe, across the sewn edge and the overhang.
Older mesh coordinates, world and backing are retained."""
def linen_sateen():
    finish_map=[('Hotel linen • satin stripe',.809),('Coverlet • fold',.675),('Sateen • ticking',.578),('French hem • pale',.485),('Cotton • oxford',.557),('Piping • bronze grey',.344)]
    for k,weight in finish_map:
        m=M(k);p=bsdf(m);g=Net(m,-2730,-1400,6)
        v=g.tc()
        luma=g.noise(v,13.32,4.144,.587,.329)
        dimples=g.noise(v,392.,5.796,.536,.349)
        u=g.noise(g.vx(v,(142.,6.,81.3)),1.,3.744,.651,.415)
        twill=g.noise(g.vx(v,(1112.,706.,912.)),1.,2.1,.433,.29)
        f=g.add(g.mul(dimples,.58),g.mul(twill,.42))
        sheen=g.map(f,.174,.712,.355,.148)
        wire(p,'Sheen Weight',sheen)
        wire(p,'Sheen Roughness',g.map(u,.276,.747,.417,.697))
        pigment=g.mix(src(p.inputs[0]),(.941,.922,.868),g.map(luma,.157,.71,.04,.469),'MULTIPLY')
        wire(p,0,g.mix(pigment,g.map(f,.124,.842,.773,1.029),weight,'MULTIPLY'))
        wire(p,'Roughness',g.mix(src(p.inputs['Roughness']),g.map(twill,.193,.803,.49,.68),.46))
        wire(p,'Specular IOR Level',.27)
        wire(p,'Normal',g.bump(twill,.000286,.53,g.bump(f,.00069,.416,g.bump(u,.00161,.226))))
def ripple_field(x,y,controls):
    d=np.zeros_like(x,dtype='f')
    for cx,cy,angle,width,length,depth,twist in controls:
        nx=x-cx;ny=y-cy
        along=(cos(angle)*nx+sin(angle)*ny)/length
        # A narrow valley with two unequal raised flanks, winding along the fold.
        a=np.exp(-.883*along**2)
        width0=width*(.874+.201*np.sin(2.735*along+.91))
        across=(ny*cos(angle)-nx*sin(angle))/width0 + twist*(along**2-.181*np.sin(4.14*along))
        ridge=.774*np.exp(-1.916*across**2)+.23*np.exp(-.271*across**2)
        ridge-=.511*np.exp(-1.49*(across-1.28)**2)+.261*np.exp(-.916*(across+1.61)**2)
        d+=a*ridge*depth
    return d

def crease_field():
    bed=O('146 / Heavenly · linen')
    co=verts_of(bed.data);x,y,z=co.T
    xx=x-1.65
    fields=[
        (.487,3.819,.503,.051,.401,.033,-.841),
        (.246,4.093,.826,.038,.338,-.027,.456),
        (.428,4.03,.533,.084,.509,.042,.513),
        (-.42,4.413,-1.283,.084,.491,.016,.65),
        (.724,4.209,1.139,.111,.386,-.032,-.612),
        (-.126,3.923,1.834,.063,.356,-.019,.381),
        (-.492,3.858,2.646,.042,.372,.023,-.431),
        (-.42,4.171,2.71,.062,.485,-.014,.627),
        (.485,4.578,-.618,.055,.618,.017,.807),
        (.834,4.363,.291,.049,.327,-.022,.256),
        (.862,4.294,.059,.026,.131,-.014,.122),
        (.816,3.917,-.468,.051,.193,.024,.452),
        (.659,4.939,1.531,.027,.279,-.012,.37),
        (-.68,4.967,.577,.074,.325,-.021,.816),
        (-.526,5.09,.527,.041,.289,-.015,.462),
        (-.082,4.829,.521,.093,.54,-.013,-.619),
        (.794,5.071,-1.93,.043,.364,.017,.671)]
    rr=random.Random(5872);U=rr.uniform
    for j in range(59):
        a,b=U(-1.146,1.084),U(3.681,5.284)
        fields.append((a,b,U(0.,pi),U(.014,.044),U(.104,.344),U(-.009,.0087),U(-1.,1.08)))
    h=ripple_field(xx,y,fields)
    w=ramp(z,.48,.657)
    # Some fill has gone to the sides of two shallow depressions.
    q0=np.exp(-((xx-.531)/.261)**2-((y-4.056)/.416)**2)
    q1=np.exp(-((xx+.481)/.224)**2-((y-3.994)/.387)**2)
    relief=h-.035*q0-.022*q1+.021*np.exp(-((xx-.147)/.284)**2-((y-4.23)/.507)**2)
    relief+=.008*np.cos(y*7.229+xx*5.4)+.00384*np.cos(y*20.03-xx*19.7)
    # The turned-back silk edge, its piping, both layers and the corner
    # return share this displacement; avoid detaching the narrow bronze thread.
    slack=(.166*np.exp(-((xx-.536)/.53)**2)+.029*np.cos(4.991*xx)) *np.exp(-((y-3.633)/.647)**2)
    outer=ramp(abs(xx),.908,1.038)
    skirt=ramp(z,.629,.141)
    scallop=.0114*np.cos(15.3*y+2.33*z+1.)+.0124*np.sin(7.356*y-1.9*z)
    pinch=-.0178*np.exp(-((y+z*.146-4.587)/.054)**2)+.023*np.exp(-((y-.189*z-3.884)/.082)**2)
    flap=ramp(y,5.177,5.263)*skirt
    co[:,2]+=w*np.maximum(relief,-.058)+skirt*(.0077*np.sin(13.6*y-1.)+.021*np.sin(3.817*xx+1.157*y)+.043*ramp(xx,.0,.933)*np.exp(-((y-3.941)/.35)**2))
    co[:,0]+=np.sign(xx)*outer*(.72*skirt+.31)*(scallop+pinch+.0071)
    co[:,1]+=slack+flap*(.031*np.sin(6.74*xx-1.5*z)+.0116*np.cos(21.13*xx+1.61*z)+.012)
    bed.data.vertices.foreach_set('co',co.ravel());bed.data.update()
    for k in (1,2):
        for side in (-1,1):
            o=O('146 / Oxford pillow · %d %d'%(k,side));p=verts_of(o.data);x,y,z=p.T
            # Gravity at the open centre, pinching inwards from sewn corners.
            w=x-(1.65+.477*side)
            d=z-.849+(k-1)*.043
            folded=[]
            for j in range(36):
                e=U(-.409,.421);b=U(.205,.338);theta=U(.895,2.23)
                if j<16:b*=-1
                if j<6:e=(.42 if j%2==0 else -.42);b=U(-.248,.268);theta=U(-.647,.651)
                folded.append((e,b,theta,U(.009,.031),U(.069,.181),U(-.012,.012),U(-.747,.956)))
            h=ripple_field(w,d,folded)
            sink=np.exp(-((w-.107*side)/.211)**2-((d-.061)/.133)**2)
            weight=1. if k==2 else .483
            inward=(.055 if side==1 else .028)*weight
            delta=(h-inward*sink+.0082*np.cos(w*17.66+d*4.612))*ramp(z,.627,.856)
            p[:,1]+=delta
            p[:,2]+=(-.0192*weight*np.exp(-((w-.012*side)/.217)**2)*ramp(d,.03,.237)+.378*h)
            p[:,0]+=ramp(z,.659,1.02)*(.0092*np.sin(15.*d+7.31*w)+.011*side)
            o.data.vertices.foreach_set('co',p.ravel());o.data.update()
linen_sateen()
crease_field()
use('V  /  Standing and sitting')
preview('238 First sound',H,(1.949,3.641,1.036),(1.732,7.414,.81),30,142,focus=5.52,fstop=6.1)
preview('239 Wind at the opening',H,(1.181,3.66,.927),(1.066,5.098,.711),40,142,focus=1.46,fstop=6.5)
preview('240 Pressed linen',H,(3.62,4.75,1.132),(2.06,3.87,.814),61,149,focus=1.684,fstop=6.813)
preview('241 Two pillows',H,(2.428,5.141,.843),(1.427,3.631,.829),63,149,focus=1.791,fstop=8.7)
preview('242 Light on the floor',H,(4.18,4.115,1.188),(1.654,5.393,.986),29,142,focus=3.657,fstop=10.)
preview('243 Shoulder height',H,(.611,3.745,1.312),(-2.461,6.758,1.146),32,149,focus=4.155,fstop=8.753)
preview('244 One side turned down',H,(4.621,4.519,1.044),(1.728,4.661,.877),38,149,focus=2.631,fstop=6.9)
preview('245 From the mirror',H,(6.31,4.111,1.213),(1.97,4.73,1.033),28,142,focus=4.84,fstop=11.3)
preview('246 Last of the rain',H,(3.503,4.928,1.138),(.656,9.424,1.244),32,74,focus=5.585,fstop=7.67)
