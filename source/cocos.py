"""The pair either side of the lunch view. Fronds are arrays of folded,
split pinnae hung on a curved rachis. Native keys move the upper fronds only.
"""
def coco_materials():
    bark=basic('Cocos • limestone dust on bark','797368',.805)
    g=Net(bark,-2182,860,5)
    uv=g.attr("Growth rings",'Vector')
    coord=g.tc()
    # A stretched crop of the scanned bark, removing the one very large repeated scar.
    scan=next(m for m in D.images if m.name.startswith('palm_tree_bark_diff'))
    q=g.tex(scan,uv)
    score=g.vd(q,(.2126,.7152,.0722))
    cloud=g.noise(g.vx(coord,(6.,7.4,4.)),1.,5.1,.612,.365)
    salt=g.noise(coord,122.,2.5,.63,.51)
    basis=g.add(g.add(g.mul(score,.69),g.mul(cloud,.337)),g.mad(salt,.256,-.018))
    patina=g.ramp(basis,[(.119,'383127'),(.32,'53504b'),(.469,'78736b'),(.647,'979286'),(.824,'a39e8b')])
    p=bsdf(bark)
    wire(p,0,patina);wire(p,'Normal',g.bump(salt,.00156,.521,g.bump(score,.00411,.571)))
    husk=basic('Cocos • petiole scars','493e2e',.839)
    shade=basic('Cocos • fibres','654b31',.743)
    stalk=basic('Cocos • midrib','657439',.536)
    leafs=[]
    for i,(dark,light) in enumerate([('102415','456023'),('183219','607934'),('1e3d12','799139'),('354817','8b9f3b'),('694820','ac833f')]):
        m=basic('Cocos • blade %d'%i,dark,.417)
        p=bsdf(m);g=Net(m,-1804,432,5)
        xyz=g.tc()
        u,v,k=g.split(g.attr('Pinna','Vector'))
        f=g.noise(xyz,6.35,3.1,.618,.281)
        veins=g.noise(g.xyz(g.mul(v,119.),g.mul(u,4.),k),1.,2.1,.43,.0)
        tex=g.add(g.mul(f,.37),g.add(g.mul(veins,.129),g.mul(k,.436)))
        pigment=g.mix(dark,light,tex)
        ribs=g.map(g.math('ABSOLUTE',v),.0,.058,1.,0.)
        tint=g.mix(pigment,'ac9b5a',g.mul(ribs,.36))
        wire(p,0,tint)
        wire(p,'Roughness',g.map(veins,.29,.648,.526,.394))
        wire(p,'Normal',g.bump(veins,.000031,.33))
        trans=g.new('BsdfTranslucent','Backlit fibre')
        wire(trans,0,g.mix(tint,(.956,1.267,.543),1.,'MULTIPLY'))
        output=first(g.nodes,'OUTPUT_MATERIAL')
        wire(output,0,g.shad(p.outputs[0],trans.outputs[0],.119 if i<4 else .128))
        leafs.append(m)
    return bark,husk,shade,stalk,leafs
def palm_at(name,X,Y,h,dx,dy,r0,r1,seed,offset):
    bark,husk,shade,stalk,leafs=cocos_pal
    rand=random.Random(seed);U=rand.uniform
    shift=height(X,Y)
    basis=K@T(X,Y,shift)
    def centre(t):
        return V((dx*(max(t,0.)**3.037 if seed==7694 else t*1.18-.18*t*t)+.034*sin(t*4*pi+.1),dy*(t if seed!=7694 else max(t,0.)**1.766)+.11*sin(7*t+.5)-.051,t*h))
    start(basis);rings=[];tex=[]
    j=0;z=-.11;line=0.
    stiff=U(-.034,.034)
    while z<h:
        dist=U(.119,.189)*(1.+.127*sin(z*2.14))
        for s0,rise in [(0.,-.0016),(.038,.00247),(.211,.0034),(.677,.00011),(.932,-.00193)]:
            t=(z+dist*s0)/h
            r=r1+(r0-r1)*exp(-max(t,0)*12.37)+.021*exp(-max(0,t)*27)+.062*max(0,t)**13
            r+=rise+.0062*cos(t*19.+.47)
            row=[]
            for k in range(42):
                a=k*tau/41
                x=centre(t)
                radial=r+.00246*sin(7*a+23*t)+.00161*sin(4*a-4*t)+.002*sin(13*a+5*t)
                cut=stiff*cos(a+4*t)+.0049*sin(a*3+t*5)+.0027*sin(a*6-t*17)
                row.append(x+V((radial*cos(a),radial*sin(a),cut)))
                tex.append((.30+.665*k/41+.032*sin(t*7),z*.611+dist*s0*.611+offset,j*.01))
            rings.append(row)
        z+=dist;j+=1
    grid(rings,bark,True)
    for j in range(0,len(rings),5):
        if U(0,1)<.861:
            a=rand.randrange(2,26)
            pipe(rings[j][a:a+rand.randrange(5,17)],U(.00085,.00249),husk,n=4)
    for j in range(19):
        a=j*tau/19
        q=V((cos(a),sin(a),0))
        rod(q*(r0*.866)+V((0,0,.038)),q*(r0*1.376)+V((0,0,-.084)),.013,husk,7,I,.009)
    head=centre(1)
    # Old petiole bases and still-hanging fruits.
    for j in range(51):
        a=2.3999*j;axis=V((cos(a),sin(a),0));r=V((-sin(a),cos(a),0))
        origin=centre(1.-(.075-.0013*j))
        profile=[]
        for d,w,Z in [(.142,.117,.0),(.163,.119,.051),(.254,.088,.067),(.336,.054,.037+U(-.044,.052))]:
            profile.append([origin+axis*d+r*s*w+V((0,0,Z-.024*s*s)) for s in (-1.,0.,1.)])
        grid(profile,husk if j<31 else shade)
        for k in range(3):
            p=rand.choice(profile[-1]);q=axis*U(.061,.286)
            rod(p,p+q+V((0,0,-U(.08,.518))),U(.0034,.0082),shade,4,I,.0007)
    for j in range(24):
        a=2.433*j
        anchor=centre(.992)+V((cos(a),sin(a),0))*U(.27,.54)
        anchor.z+=U(-.31,.064)
        C=T(*anchor,a)@R(.73,'Y')
        lathe((0,0,0),[(.001,-.146),(.073,-.114),(.102,-.063),(.115,.026),(.083,.091),(.044,.137),(.01,.146)],M('Drupe') if j%3 else husk,12,C)
    o=finish('Hawker • '+name+' / stem')
    growth=np.zeros((len(o.data.vertices),3),'f');growth[:len(tex)]=tex
    attr(o.data,'Growth rings',growth,'FLOAT_VECTOR')
    start(basis);leaf_uv=[];codes=[]
    for j in range(31):
        age=j/30
        alpha=j*2.39996+U(-.221,.218)+offset
        axis=V((cos(alpha),sin(alpha),0));r=V((-axis.y,axis.x,0))
        origin=centre(1.-.046*age)
        length=U(4.257,5.661)*(1.-.515*(1.-age)**5)
        elev=1.575-1.568*age+U(-.146,.149)
        curve=.692+1.064*age+U(-.242,.189)
        side=U(-.2,.221)
        dead=(age>.884 and U(0,1)<.036)
        def root(t):
            at=elev-t*curve
            xyz=origin+axis*length*((sin(elev)-sin(at))/curve)+r*length*side*t*t
            xyz.z+=length*(cos(at)-cos(elev))/curve
            return xyz
        last=root(0.)
        for b in range(1,22):
            t=b/21;vtx=root(t)
            rod(last,vtx,.044*(1-t)+.0052,stalk if not dead else shade,7,I,.043*(1-t)+.0041)
            last=vtx
        count=rand.randrange(47,67)
        colour=rand.randrange(1,4) if j<7 else rand.randrange(3)
        for dir in (-1,1):
            tilt=U(-.275,.295)
            for k in range(count):
                t=.093+.903*(k+U(.0,.7))/count
                if t>.65 and U(0,1)<.098:continue
                up=V((0,0,1))
                p0=root(t);ang=elev-t*curve
                tangent=axis*cos(ang)+up*sin(ang)
                wind=U(-.157,.142)+.081*sin(t*17)
                l=length*.194*(.112+.928*sin(t*pi)**.63)*U(.871,1.112)
                if U(0,1)<.061:l*=U(.29,.691)
                spread=1-t**5*.596
                w=.0362*(1.-t**4*.572)*U(.76,1.218)
                twist=tilt+U(-.35,.287)+.123*sin(t*38.+j)
                angle=U(.31,.681)+.467*t
                sag=U(.571,1.016)+age*.498
                randomtone=U(.051,.978)
                startpoint=len(verts);blade=[]
                for u in (0,.163,.396,.677,.863,1.):
                    centreline=p0+r*(dir*l*spread*(u-.235*u*u))+tangent*(u*angle*l)
                    centreline.z+=l*(twist*u*.323-sag*u*u*.665)
                    centreline+=axis*(wind*u*u*l)
                    width=w*(1.-.992*u**3.41)
                    row=[]
                    for v in (-1,0,1):
                        row.append(centreline+tangent*v*width+up*(v*(.173+twist)-.273*abs(v))*width)
                        codes.append((u,v,randomtone))
                    blade.append(row)
                leaf_uv.append((startpoint,len(codes)-18))
                grid(blade,leafs[4] if dead or (age>.82 and randomtone<.013) else leafs[colour],True,False,dir==1)
    ob=finish('Hawker • '+name+' / wind in the crown')
    a=np.zeros((len(ob.data.vertices),3),'f');b=np.array(codes,'f')
    for i,k in leaf_uv:a[i:i+18]=b[k:k+18]
    attr(ob.data,'Pinna',a,'FLOAT_VECTOR')
    points=verts_of(ob.data);x,y,z=points.T
    w=ramp(np.hypot(x-head.x,y-head.y),.24,4.353)
    flex=a[:,0]**2
    phase=offset+.784*x+.931*y+.441*z
    u=w*.127;v=(w*.072+.048*flex)
    flexplant(ob,[(162+seed%11,np.stack((u*.42,-u,np.sin(phase)*u*.541),1),offset,'Crown'),
                  (67+seed%27,np.stack((v*np.cos(phase),v*np.sin(.641*phase),.79*v*np.sin(phase)),1),offset+2.,'Fronds'),
                  (24+seed%7,np.stack((flex*np.sin(3.6*phase)*.011,flex*np.cos(2*phase)*.007,flex*np.sin(2*phase)*.013),1),offset*.31,'Pinnae')])
cocos_pal=coco_materials()
for stem in ('Plant / Hawker / High palm','Plant / Hawker / High palm.001'):
    D.objects.remove(O(stem),do_unlink=True)
palm_at('Cocos 1',13.712,16.401,13.614,-.932,-.792,.173,.145,535,.748)
palm_at('Cocos 2',8.139,20.45,10.532,-1.466,.285,.161,.146,5351,.116)
# The lower crown, to the left behind the camera, casts the foreground pattern.
D.objects.remove(O('Plant / Hawker / High palm.003'),do_unlink=True)
palm_at('Cocos 3',4.893,12.522,12.312,5.671,7.365,.189,.139,7694,1.612)
def lash():
    # Slender pale leads winding around the lit palm trunks in the beach study.
    cord=basic('Cocos • cloth-covered cord','b6ae8b',.516)
    pin=basic('Cocos • light socket','6e614b',.41,.311)
    bulb=basic('Cocos • pearl','cacabd',.291,Coat_Weight=.412)
    for index,seed in [(1,771),(2,1614)]:
        ob=O('Hawker • Cocos '+str(index)+' / stem')
        p=verts_of(ob.data)
        g=np.empty((len(p),3),'f')
        ob.data.attributes['Growth rings'].data.foreach_get('vector',g.ravel())
        count=np.nonzero(np.abs(g[:,0])<.0001)[0][0]
        arr=p[:count].reshape(-1,42,3)
        ff=arr.mean(axis=1)
        xy=np.mean(arr[:,:-1],axis=1)
        rr=random.Random(seed);U=rr.uniform
        start(ob.matrix_world.copy())
        points=[];z=.0341
        for j in range(42*17):
            r=j%41
            col=arr[:,r];i=max(1,np.searchsorted(ff[:,2],z))
            t=max(0.,min(1.,(z-ff[i-1,2])/(ff[i,2]-ff[i-1,2])))
            pt=V(lerp(col[i-1],col[i],t))
            radial=pt-V(lerp(xy[i-1],xy[i],t))
            out=radial.normalized()
            q=pt+.0049*out;points.append(q)
            if (j+3)%9==0:
                rod(q,q+.008*out,.0039,pin,7)
                q+=.013*out
                lathe(q,[(.0,-.007),(.0051,-.003),(.0054,.002),(.003,.006),(.0,.008)],bulb,8)
            z+=.00598+U(-.0009,.0008)+.000874*sin(j*.12)
        pipe(points,.00214,cord,n=6)
        finish('Hawker • coiled line '+str(index))
lash()
