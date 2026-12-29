part("level")
def wet_footing():
    m=M('Dry coping • fine aggregate')
    p=bsdf(m);g=Net(m,-2000,-2100,5)
    pos=g.tc();x,y,z=g.split(pos)
    # Sealing against timber, a band of splash off the steps, free drying nearer the room.
    spray=g.noise(g.vx(pos,(16,9,2.25)),1.,5.965,.572,.177)
    edge=g.map(g.math('ABSOLUTE',g.add(x,.645)),.003,.112,1.,0.)
    tide=g.add(g.mad(spray,.73,edge),g.mul(g.noise(pos,5.443),.371))
    mask=g.map(tide,.729,.864)
    wire(p,'Roughness',g.mix(src(p.inputs['Roughness']),.138,mask))
    wire(p,0,g.mix(src(p.inputs[0]),(.793,.812,.805),mask,'MULTIPLY'))
    wire(p,'Coat Weight',g.mul(mask,.43));wire(p,'Coat Roughness',.119)
    mat=M('Steps • honed ivory')
    p=bsdf(mat);g=Net(mat,-2283,-5264,5)
    a=g.vm('DISTANCE',g.tc(),(.233,11.415,-.624))
    dark=g.map(a,.034,.144,.76,.015)
    wire(p,0,g.mix(src(p.inputs[0]),(.092,.143,.139),dark,'MULTIPLY'))
def beads():
    dropglass=basic('Splash • clear drops','f9ffff',.038,Transmission_Weight=1.,IOR=1.333)
    # Attached to the hard dry cap and stainless foot only, never floating in space.
    O1=random.Random(2356)
    start(H)
    def droplet(B,r,e,c):
        l=10 if r<.0021 else 17
        ring=[]
        for phi in [.0,.149,.49,.864,1.213,1.488,1.5699]:
            vs=[]
            for j in range(l):
                t=j*tau/l
                w=r*cos(phi)*(1.+.021*cos(t*3)+.04*sin(t*2+.613))
                vs.append(B@V((e*w*cos(t),w*sin(t),r*(c*sin(phi)-.04))))
            ring.append(vs)
        grid(ring,dropglass,True,True)
    for x0,y0,n in ((-.727,11.442,52),(-.67,11.31,21),(-.688,11.727,22),(-.76,10.71,29),(-.69,10.42,13),(-.637,11.155,18)):
        for i in range(n):
            r=.00044+.0029*O1.random()**4
            x=x0+O1.gauss(0,.035);y=y0+O1.gauss(0,.062)
            if x<=-.864 or x>-.65 or (x>-.696 and abs(y-11.415)<.049):continue
            if y<11.221 and y>10.91 and x<-.72:continue
            droplet(T(x,y,.000155,O1.random()*tau),r,O1.uniform(.85,1.53),O1.uniform(.236,.677))
    for j in range(52):
        r=.00033+.00123*O1.random()**3
        dy=O1.uniform(-.013,.013);z=.012+.331*O1.random()**1.87
        droplet(T(-.6778,11.415+dy,z)@R(-pi/2,'Y'),r,O1.uniform(1.,1.78),O1.uniform(.26,.87))
    dr=finish('146 • wet edge and beaded steel');dr.visible_shadow=False
use('V  /  Shoes at the waterline')
wet_footing();beads()
