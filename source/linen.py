part("weave")
def pareo():
    use('V  /  The late lunch')
    linen=cloth_shader('Pareo • sea-washed cotton','c7c1ac','fffdf6','184358',True)
    thread=basic('Pareo • flax edge','d5ceb5',.721,Sheen_Weight=.431)
    me=O('Hawker / Teak table 02').data
    v=[V(i)for i in verts_of(me)[440:448]]
    right=(v[5]-v[4]).normalized()
    forward=(v[6]-v[5]);forward.z=0;forward.normalize()
    up=V((0,0,1.))
    centre=v[4].lerp(v[5],.5)
    y0=forward.dot(v[7]-v[4]);z0=(v[7]-v[4]).z
    r=.00445
    def smooth(t):
        u=max(.0,min(1.,t));return u*u*(3.-2*u)
    rows=[];coords=[]
    stages=[(-2,t)for t in np.linspace(1.,0.,148,endpoint=False)]+[(-1,t)for t in np.linspace(0.,1.,10,endpoint=False)]
    stages+=[(0,t)for t in np.linspace(0.,1.,13,endpoint=False)]+[(1,t)for t in np.linspace(0.,1.,18,endpoint=False)]+[(2,t)for t in np.linspace(0.,1.,93)]
    for band,t in stages:
        row=[]
        for i,u in enumerate(np.linspace(-.5,.5,134)):
            w=abs(u)*2;v=0.
            b=cos(7*u-.54)
            end1=.437+.076*u+.032*b-.009*sin(18*u-.2)
            end2=.268-.067*u-.018*b+.007*sin(18*u-.2)
            p=15*u-.312
            # The small folds near the crown open into deeper flutes under gravity.
            q=2*t if abs(band)==2 else 0.
            crease=sin(p+.63*q)+.407*sin(21*u+1.47*q+2.)+.266*sin(38.*u+q)
            crumple=.79*cos(21*u-4*q)+.471*sin(41*u+2.7*q+1.)+.432*cos(62*u+9.3*q+1.)
            selvedge=.51+.48*sin(31*u)
            puckering=.00051*cos(127*u-1.63*q)+.000376*sin(97*u+3.4*q)
            edge=smooth((w-.882)/.121)
            k=.000672+.000912*selvedge+.00097*edge+.00352*exp(-((u-.36)/.026)**2)+.00235*exp(-((u+.254)/.03)**2)
            x=.304*u-.018+.0037*sin(11*u-.6)+.00158*sin(31*u)
            if band==-2:
                s0=t*end1
                y=-r-t*(.032+.018*crease+.00234*crumple+.0039*cos(53*u+11.3*t)+.017*edge)
                y+=.007*t*sin(3.46*t+.73*u)+puckering*t
                x+=.014*t*(1.16+u+.48*sin(p+2*t))-.013*edge*t
                z=-s0+.0058*sin(9*u+3.1*t)*t*t-k*.1
                v=.543*(1.-t)
            elif band==-1:
                angle=pi*(1.-t*.5)
                y=r*cos(angle);z=(r+k)*sin(angle);v=.543+.009*t
            elif band==0:
                y=y0*t;z=z0*t+r+k+.00224*(1+crease*.421)*sin(pi*t)
                v=.552+.04*t
            elif band==1:
                angle=pi*(.5-.626*t)
                y=y0+r*cos(angle);z=z0+(r+k)*sin(angle);v=.592+.012*t
            else:
                s0=t*end2
                y=y0+r*cos(.126*pi)+.135*smooth(s0/.245)+.391*s0*(1.-smooth(s0/.179))
                z=z0-r*sin(.126*pi)-s0
                y+=t*(.019+.011*crease+.0023*crumple+.0012*sin(61*u+4.61*t)+.0059*edge)
                x-=.016*t*(1+.319*sin(p-2.4*t)+u)
                v=.604+.396*t
            if abs(band)==2:
                # Flat-felled seam, and a trace of scalloping on the hems.
                k0=exp(-((t-.978)/.011)**2)
                y+=copysign(.00083*k0+.00112*edge+.00144*crumple*t**8,band)
                z+=t**6*(puckering+.0023*cos(47*u+7.31*t))
            row.append(centre+right*x+forward*y+up*z)
            coords.append((.31*(u+.5),v,0.))
        rows.append(row)
    start(K);grid(rows,linen)
    o=finish('Hawker / Linen on the empty chair')
    attr(o.data,'Woven',coords,'FLOAT_VECTOR')
    # Binding made of the same moving surface as the main cloth.
    b=o.modifiers.new('Hem weight','SOLIDIFY');b.offset=0.;b.thickness=.00286;b.use_rim=True
    b.material_offset_rim=1;o.data.materials.append(thread)
    b=o.modifiers.new('Rounded binding','BEVEL');b.width=.000813;b.segments=2;b.use_clamp_overlap=False;b.limit_method='ANGLE';b.angle_limit=.95
    pts=verts_of(o.data)
    modes=[]
    for i,(duration,scale) in enumerate([(95.29,.0061),(41.53,.00263)]):
        wave=np.zeros_like(pts)
        for j,(band,t)in enumerate(stages):
            if band!=-2:continue
            x=pts[j*134:(j+1)*134,1]-centre.y
            weight=t**2.72*scale
            wave[j*134:(j+1)*134,0]=weight*(.86+.719*np.cos(x*18.+t*7+i))
            wave[j*134:(j+1)*134,1]=weight*(.741+.244*np.sin(x*19.))
            wave[j*134:(j+1)*134,2]=weight*.216*np.cos(t*11.+x*23.)
        modes.append((duration,wave,i*2.89,'Hem %d'%(i+1)))
    flexplant(o,modes)
pareo()
use('V  /  Standing and sitting')
preview('220 Someone was here',Dine,(.853,-.331,.613),(-.164,.041,.097),44,157,focus=1.107,fstop=11.)
preview('221 Two plates',Dine,(1.006,.587,.837),(.014,.041,.067),44,157,focus=1.164,fstop=11.1)
preview('222 Flax and pepper',Dine,(-1.795,-.366,.169),(-.971,-.026,-.071),48,157,focus=.819,fstop=7.6)
preview('223 Two cups',Dine,(.768,.455,.433),(.041,.112,.062),47,157,focus=.826,fstop=14.)
preview('224 The sea breeze',Dine,(-1.642,.342,.351),(-.354,.087,.016),44,157,focus=.876,fstop=8.6)
preview('225 Grill marks',Dine,(.52,.09,.218),(.227,-.029,.036),55,157,focus=.352,fstop=12.)
