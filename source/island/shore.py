"""Consolidate the beach, the berm and the route into a single continuous relief."""
remove('03',('Beach •',))
remove('08',('Footpath',))
remove('15',('Fallen leaves',))
remove('14',('Garden lights',))
group('Island  /  Coral strand')
coastline=[(280,258),(292,217),(334,174),(399,163),(469,170),(536,177),(637,143),(713,111),(754,110),(778,145),(781,206),(742,259),(681,316),(650,358),(551,370),(463,369),(401,369),(355,349),(307,343),(292,312)]
upper=spline(route([(339,260),(392,234),(487,247),(536,252),(662,222),(715,204),(733,189)]),8)
additional=[spline(route(trace),5) for trace in [
 [(722,196),(728,222),(715,262)],[(339,260),(318,262),(303,276),(307,310)],[(418,333),(425,306)],[(350,263),(352,286),(348,300)],[(742,201),(732,183),(746,168),(769,164)],[(663,217),(707,216),(734,199)],[(412,251),(416,268),(423,276)]]]
coastxy=np.array([a[:] for a in spline(route(coastline),11,True)],dtype='f')
def contourfield(ax,ay,points,radius,closed=False):
    d=np.full((len(ay),len(ax)),radius**2,dtype='f')
    inner=np.zeros_like(d,dtype=bool)
    end=np.roll(points,-1,0) if closed else points[1:]
    for (x0,y0),(x1,y1) in zip(points,end):
        col=slice(*np.searchsorted(ax,[min(x0,x1)-radius,max(x0,x1)+radius]))
        row=slice(*np.searchsorted(ay,[min(y0,y1)-radius,max(y0,y1)+radius]))
        x=ax[col][None,:]-x0;y=ay[row,None]-y0
        u=x1-x0;v=y1-y0
        f=np.clip((x*u+y*v)/(u*u+v*v+1e-7),0,1)
        d[row,col]=np.minimum(d[row,col],(x-f*u)**2+(y-f*v)**2)
        if closed and abs(v)>.0001:
            row2=slice(*np.searchsorted(ay,sorted([y0,y1])))
            inner[row2,:]^=ax[None,:]<x0+(ay[row2,None]-y0)*u/v
    return np.sqrt(d)*np.where(inner,-1,1).astype('f')
def sandmaterial():
    m=mat('Coral strand • wet and dry','f9ead4',.81)
    uv=vector_map((.378,.105,.0),(-.119,.35,.0),(.486,.563))
    disp=texture('coast_sand_01','disp',uv,-622,-426)
    albedo=texture('coast_sand_01','diff',uv,-794,171)
    att=node('Attribute',-624,465);att.attribute_name='Seafloor'
    mul=node('MixRGB',-76,271);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.807
    val=node('RGBToBW',-578,157);link(albedo,val,0)
    mapcurve(val,mul,2,[(.041,.377),(.315,1.119)],-365,212)
    link(att,mul,1)
    mapcurve(att,bs,'Roughness',[(.105,.228),(.976,.862)],-161,-84,'Alpha')
    co=node('TexCoord',-912,-656)
    n=node('TexNoise',-654,-665,Scale=344,Detail=3.4,Roughness=.586);link(co,n,0,'Object')
    refracted_light(mul,co,3.08,.47,True,att)
    h=node('Bump',-332,-456,Distance=.0243,Strength=.68)
    link(disp,h,'Height')
    h2=node('Bump',-92,-533,Distance=.00151,Strength=.725)
    link(n,h2,'Height');link(h,h2,'Normal');link(h2,bs,'Normal')
    return m
def terrain():
    global ax,ay,elev,coast_d,trail_d
    cx,cy=xy(326,305)
    ax=np.r_[np.linspace(-231.5,cx-13.861,199,endpoint=False),np.linspace(cx-13.861,cx+13.861,618,endpoint=False),np.linspace(cx+13.861,231.5,1272)].astype('f')
    ay=np.r_[np.linspace(-135.6,cy-14.14,269,endpoint=False),np.linspace(cy-14.14,cy+2.21,351,endpoint=False),np.linspace(cy+2.21,159.41,688)].astype('f')
    x,y=np.meshgrid(ax,ay)
    coast_d=contourfield(ax,ay,coastxy,23,True)
    trail_d=np.full_like(x,5.)
    for j,path in enumerate([spine,upper]+additional):
        d=contourfield(ax,ay,np.array([a[:] for a in path],dtype='f'),4.91)
        trail_d=np.minimum(trail_d,d*(1.188 if j else 1.))
    a=values(x,y,6.22,7);b=values(x,y,1.84,17);c=values(x,y,.594,37);f=values(x,y,.189,33)
    broad=values(x,y,17.115,53)*1.801+a*1.051+.516*b+.159*c+.05*f
    coast_d+=broad*ss(-12.62,-.36,coast_d)
    d=coast_d
    z=np.interp(d,[-24,-11.08,-7.534,-4.37,-2.071,-.661,.0,1.98,4.76,9.96,17.58,21],[1.806,1.806,1.775,1.293,.567,.181,.013,-.288,-.538,-1.087,-2.383,-3.714]).astype('f')
    z-=30.0*ss(10.7,19.35,d)
    sea=ss(1.04,12.98,d)
    dry=ss(.339,-.731,d)
    path=1-ss(1.351,2.197,trail_d+.143*b+.117*c+.1*f)
    z+=ss(-16.96,-5.848,d)*(.068*a+.046*b+.026*c+.008*f)
    z+=.033*np.cos(5.17*d+1.673*a+b+c*.511)*sea +.055*np.sin(1.567*d+.7*b)*sea
    z+=(.0164*c+.00682*f)*dry-.0121*path
    z-=.0127*path*(1-ss(.066,.231,abs(trail_d-.758+.062*b)))
    # Keep the stair by the path usable and underfloor sand below interior floors.
    z+=(1-dry)*(.00962*f+.0071*c)
    # sand grades naturally into the stools and the four table settings
    xx=xy(326,305)[0]-x;yy=xy(326,305)[1]-y
    apron=(1-ss(9.7,13.312,abs(xx)))*ss(4.583,6.155,yy)*(1-ss(9.884,12.56,yy))
    inside=apron>0.0
    z[inside]=z[inside]*(1-apron[inside])+apron[inside]*drift(xx[inside],yy[inside])
    # The sand below the sea-facing chairs is almost level in the reference view.
    bench=ss(-4.,2.,xx)*(1-ss(17.85,26.4,xx))*ss(10.,15.6,yy)*(1-ss(24.74,31.615,yy))
    z=z+bench*np.maximum(0.,1.787+.012*b+.009*c+.007*f-z)
    px=xy(379,309)[0]-x;py=xy(379,309)[1]-y
    hard=(1-ss(21.88,22.713,abs(px)))*ss(-9.445,-8.446,py)*(1-ss(24.8,29.1,py))
    z=np.minimum(z,1.804+2.0*(1-hard))
    pit=(1-ss(11.31,11.68,abs(px)))*ss(10.47,11.008,py)*(1-ss(19.138,19.72,py))
    z-=1.534*pit
    # Carve the dry terrain under the courtyard basins, leaving full wall returns.
    # Only sample the immediate neighbourhood of each pool.
    for u,v,a,L,w,d0 in courts:
        xo,yo=xy(u,v)
        ia=slice(*np.searchsorted(ax,[xo-w-4.,xo+w+4.]))
        ja=slice(*np.searchsorted(ay,[yo-w-4.,yo+w+4.]))
        rx=x[ja,ia]-xo;ry=y[ja,ia]-yo
        dx0=abs(rx*cos(a)+ry*sin(a))-.5*L
        dy0=abs(-rx*sin(a)+ry*cos(a))-.90
        z[ja,ia]-=1.046*(1.-ss(.171,.426,np.maximum(dx0,dy0)))
    damp=1-ss(-2.21,-.44,d+.28*b+.136*c+.056*f)
    diff=np.array([.885,.759,.561])[None,None,:]
    tone=(.723+.264*damp+.074*a+.054*c+.063*f-.113*path)
    # thin lines of organics left behind at the high tide
    darkband=1-ss(.022,.257,abs(d+1.362+.163*c+.076*f))
    tone-=darkband*ss(-.163,.431,c+.5*f)*.148
    rgba=np.ones((*z.shape,4),dtype='f')
    rgba[:,:,:3]=tone[:,:,None]*diff
    rgba[:,:,:3]+=(sea[:,:]*.663)[:,:,None]*np.array([-.497,.062,-.083])
    rgba[:,:,3]=.052+.931*damp
    elev=z.astype('f')
    numeric_surface("Island / Beach and paths",N,x,y,elev,sandmaterial(),rgba)
def level(p,arr=None):
    x,y=p[0],p[1]
    if arr is None:arr=elev
    i=np.searchsorted(ax,x)-1;j=np.searchsorted(ay,y)-1
    if not(0<=i<len(ax)-1 and 0<=j<len(ay)-1):return -3.68
    fx=(x-ax[i])/(ax[i+1]-ax[i])
    fy=(y-ay[j])/(ay[j+1]-ay[j])
    return float((1-fy)*((1-fx)*arr[j,i]+fx*arr[j,i+1])+fy*((1-fx)*arr[j+1,i]+fx*arr[j+1,i+1]))
terrain()
def sit_vegetation():
    bpy.context.view_layer.update()
    for c in [oldgroup('14'),oldgroup('15')]:
        for o in list(c.objects):
            if not o.name.startswith(('Cocos','Calophyllum','Scaevola','Pandanus')):continue
            v=o.matrix_world.translation
            x,y,_=P.inverted()@v
            u,w,_=K.inverted()@v
            p=N.inverted()@v; h=level(p)
            if (-23.41<x<22.7 and -8.974<y<29) or (-13.6<u<12 and -6.294<w<11.382) or (abs(u)<10.1 and w>0) or h<.251:
                rm(o);continue
            o.location.z=h-.105 if o.name.startswith(('Cocos','Calophyllum')) else h-.041
sit_vegetation()
still("51 Tide line",N,(*xy(505,373),1.863),(*xy(433,353),1.592),36)
chart=still("52 Over island",N,(0,0,514),(0,0,0),24)
chart.matrix_world=N@T(0,-8.1,563)
still("53 Landing",N,(*spine[7],3.369),(*landing,3.527),27)
still("54 Beachfront",K,(9.57,12.35,1.459),(.567,7.174,1.392),27,(0,-.074))
still("55 Frangipani",N,(*spine[98],3.387),(*spine[106],3.278),32)
for additional_module in ['gardens','beach','shelters']:
 part(additional_module)

