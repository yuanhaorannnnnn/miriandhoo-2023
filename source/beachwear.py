"""A few guest details by Hawker. These are art direction, not observations.
Fold from the measured tangent plane of the actual chairs, not from world zero."""
if 'cloth_shader' not in globals():part('weave')
use('V  /  Under the two palms')
def a_day_away():
    K=O('Hawker / Teak table 02').matrix_world.copy()
    mat=basic('Straw • sand flecked plait','c7935f',.602)
    g=Net(mat,-1861,641,5);p=bsdf(mat)
    uv=g.attr('Raffia','Vector');d,y,z=g.split(uv)
    dust=g.noise(g.tc(),168.,4.449,.537,.617)
    thread=g.noise(g.vx(uv,(171.,9.84,1.)),1.,3.416,.471,.186)
    strip=g.math('SINE',g.mad(d,tau*172,g.mul(y,1441.)))
    plait=g.mul(strip,.13)
    cover=g.add(plait,g.add(g.mul(dust,.619),g.mul(thread,.411)))
    wire(p,0,g.ramp(cover,[(.15,'6b4324'),(.391,'b27a41'),(.612,'dfb46d'),(.871,'ffe3b5')]))
    wire(p,'Normal',g.bump(strip,.00063,.411,g.bump(dust,.0002,.58)))
    ribbon=basic('Band • washed indigo','2c313e',.563,Sheen_Weight=.31)
    seat=T(11.232,17.392,-.18820174,-.062)
    start(K@seat@T(-.018,-.002,.46615,.367))
    profiles=[]
    def shape(r,h,a,flat=False):
        fw=max(0.,(r-.085)/.081)
        tilt=fw**1.56*(.0052*cos(3*a+1.4)+.008*cos(2*a+1.11)-.004*sin(a))
        r0=r*(1+.011*sin(2*a)+.0041*cos(3*a))
        x=r0*cos(a);y=1.059*r0*sin(a)
        return V((x,y,h+.0187+tilt+(.0 if flat else .00046*sin(193*a-85*h))))
    def spiral(t):
        if t<.317:
            u=t/.317
            return .167-.072*u,.0071*(1.-u)**1.2
        if t<.717:
            u=(t-.317)/.4
            return .095-.018*u+.0032*sin(pi*u),.098*u**.954
        u=(t-.717)/.283
        return .077*max(.001,cos(1.565*u)),.098+.014*sin(pi*u*1.086)-.011*u*u
    A=256
    for it,t in enumerate(np.linspace(.0,1.,451)):
        r,h=spiral(t)
        # Soft paired ridges and a slightly pinched crown.
        row=[]
        for i in range(A+1):
            a=tau*i/A
            v=shape(r,h,a)
            scale=sin(t*tau*75+1.27*sin(a*127.))*.00047
            v+=V((cos(a),1.023*sin(a),.0))*scale if .317<t<.717 else V((0,0,scale))
            if t>.53:
                v.z-=.0111*sin(a)**2*min(1.,(t-.53)*2.38)*(r/.082)**2
                v.x*=1.-.071*min(1.,(t-.53)*2.92)*cos(a)**4
            row.append(v)
        profiles.append(row)
    grid(profiles,mat,True)
    samples=[(i/A,t,1.)for t in np.linspace(0,1,451)for i in range(A+1)]
    brim=profiles[0]
    pipe(brim,.00137,mat,n=8,loop=True)
    rows=[]
    for h in [.007,.009,.026,.031]:
        r=.095-.018*h/.098+.0032*sin(pi*h/.098)+.00194
        rows.append([shape(r,h,tau*i/149,True)for i in range(149)])
    grid(rows,ribbon,True,True)
    for row in [rows[0],rows[-1]]:pipe(row,.00089,ribbon,n=5,loop=True)
    for j in [-1,1]:
        fillet(T(-.097,0,.039,.0)@R(-pi/2,'Y'),(.0,j*.018,0),(.018,.035,.0036),.0014,ribbon,4)
    off=min(v.z for v in verts)
    for v in verts:v.z+=.000091-off
    hat=finish('Hawker / Under the table edge')
    samples.extend([(0.,0.,0.)]*(len(verts)-len(samples)))
    attr(hat.data,'Raffia',samples,'FLOAT_VECTOR')
    # Recover each tilted backrest from the completed fabrication geometry.
    row=O('Hawker / Row of sun')
    me=row.data;p=verts_of(me)
    ix=next(i for i,m in enumerate(me.materials)if m.name.startswith('Cabana • woven sling'))
    mid=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',mid)
    loops=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',loops)
    n=np.empty(len(mid),'i');me.polygons.foreach_get('loop_total',n)
    groups=np.unique(loops[np.repeat(mid==ix,n)]).reshape(20,-1)
    daybeds=[]
    for sel in groups[1::2]:
        points=p[sel].astype('d');centre=points.mean(0)
        w,axes=np.linalg.eigh((points-centre).T@(points-centre))
        z=V(axes[:,0]);y=V(axes[:,2])
        if z.z<0:z=-z
        if y.z>0:y=-y
        x=y.cross(z)
        C=Matrix((x,y,z)).transposed().to_4x4();C.translation=V(centre)
        daybeds.append(C)
        ext=np.ptp((points-centre)@axes,axis=0)
        assert np.allclose(ext,[.071,.616,.842],atol=.0002),(ext,centre)
    cream=cloth_shader('Beach towel • put out to dry','aaa89b','fffdee','375872',True)
    blue=cloth_shader('Beach towel • dove blue','547685','bad5d1','d6e0d5',True)
    for j,ind in enumerate((1,4,7,9)):
        C=daybeds[ind]
        wid=[.408,.413,.353,.313][j];shift=[-.031,.047,-.069,.03][j]
        beta=asin(-C[2][1]);fall=pi/2+beta
        flecks=[];grid0=[]
        # From the uncovered lower half, over the back, then a small
        # freely hanging length on the side visible from the lunch table.
        radius=.053
        beginning=.18+.059*sin(2+j*.8)
        hem0=.399-beginning
        drape=.159+.057*j
        total=hem0+radius*fall+drape
        start(K@C)
        for i in range(131):
            t=i/130;line=[]
            for k in range(61):
                u=k/60.-.5
                a=min(1.,max(0.,(t*total-hem0)/(radius*fall)))
                arc=fall*a
                curl=sin(7.44*u+j*3.1)*.00457+.00671*sin(29.44*u+j*1.31)
                x=shift+u*wid+.019*sin(t*2.7+j)+.026*(t-.386)
                s0=t*total
                if s0<hem0:
                    y=-beginning-s0+curl*(1.-s0/hem0)
                    z=.0355+.000161+.00392*sin(u*17+t*1.87+j)**2+.00187*sin(u*36-t*5+j)**2
                    z+=.0051*exp(-254.*(t-.043-.087*u)**2)
                else:
                    tail=max(0.,s0-hem0-radius*fall)
                    y=-.399-radius*sin(arc)-cos(arc)*tail
                    z=.04+radius*(cos(arc)-1)-sin(arc)*tail
                    wave=(.018*sin(19.68*u+t*2.71+j)+.010*cos(u*43.47+j+t*5.1))*tail/drape
                    y+=wave*sin(arc);z-=wave*cos(arc)
                    y+=curl*.97*tail/drape;z+=.014*sin(4.98*u+j)*tail/drape
                line.append(V((x,y,z)))
                flecks.append(((u+.5)*.31,t,1.))
            grid0.append(line)
        grid(grid0,cream if j in (0,1,3) else blue,True)
        ob=finish('Hawker / Towel on the sand '+str(j+1))
        attr(ob.data,'Woven',flecks,'FLOAT_VECTOR')
        mod=ob.modifiers.new('Cotton loops','SOLIDIFY');mod.thickness=.0037;mod.offset=-1.
        ob['Seat']=ind
    use('V  /  Standing and sitting')
    preview('301 Just before lunch',K,(10.437,16.722,1.038),(11.209,17.443,.326),51,76,fstop=5.15)
    preview('302 Sand in the brim',K,(11.616,16.912,.579),(11.224,17.393,.349),64,76,fstop=8.8)
    preview('303 Damp linen',K,(9.861,20.302,1.084),(8.813,23.239,.598),56,76,fstop=5.8)
a_day_away()
