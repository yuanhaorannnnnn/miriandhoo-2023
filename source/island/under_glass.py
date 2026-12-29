"""Observatory beneath 146. Small living details are conjectural, not a species survey.
The shoal and the patch reef live in the same water as the rest of the island.
"""
def glass_bottom():
    sand=mat('Sea fan • limestone','5b7058',.81,0,'adb58b',(66,72,53),.0027)
    rust=mat('Branch • ochre','554e2d',.766,0,'ab914b',(98,93,57),.00118)
    cold=mat('Branch • lichen','405c52',.861,0,'659883',(123,124,118),.00124)
    pale=mat('Branch • tips','d3bc7b',.817,0,'c2c795',(108,82,65),.00076)
    stone=mat('Table coral • rose','55382f',.78,0,'986351',(179,146,83),.0046)
    local=random.Random(146);rn=local.uniform
    xx,yy,zz,_,_=reef_grid
    def height(x,y):
        pt=N.inverted()@H@V((x,y,0))
        i=np.searchsorted(xx,pt.x)-1;j=np.searchsorted(yy,pt.y)-1
        t=(pt.x-xx[i])/(xx[i+1]-xx[i]);u=(pt.y-yy[j])/(yy[j+1]-yy[j])
        return float((zz[j,i]*(1-t)+zz[j,i+1]*t)*(1-u)+(zz[j+1,i]*(1-t)+zz[j+1,i+1]*t)*u-pt.z)
    start(H)
    for x,y,r in [(-6.84,3.16,.391),(-7.36,4.46,.321),(-5.283,3.077,.437),(-4.743,4.666,.264),(-5.67,4.871,.231),(-6.642,5.228,.396),(-3.947,6.201,.29),(-3.135,6.764,.448),(-2.747,5.719,.372),(-6.15,3.226,.245)]:
        z=height(x,y)
        root0=V((x,y,z-.092))
        # Low calcium mound. Basal roots emerge through the actual sampled seabed.
        oval(I,root0,(r*.767,r*.71,.168),sand,16)
        branch=local.choice([cold,rust])
        for j in range(13):
            az=tau*(j*.38197)
            scale=rn(.86,1.28)*r
            t=(j/13)**.67
            outward=V((cos(az),sin(az),rn(.625,1.367))).normalized()
            p=root0+V((.136*t*cos(az),.136*t*sin(az),rn(.025,.128)))
            top=p+outward*(scale*.92)
            end=top+V((rn(-.017,.017),rn(-.017,.017),rn(.047,.092)))
            rod(p,top,.027,branch,9,r2=.0132)
            rod(top,end,.014,branch,8,r2=.007)
            oval(I,end,(.007,.007,.009),pale,7)
            for k in range(9):
                b=az+2.39996*k;v=V((cos(b),sin(b),rn(.44,1.641)))
                p0=p.lerp(top,(k+1)/10)
                q=p0+v*rn(.032,.058)+outward*.024
                tip=q+V((.002*cos(b),.005*sin(b),rn(.017,.051)))
                rod(p0,q,.013,branch,7,r2=.0078)
                rod(q,tip,.0078,branch,7,r2=.0049)
                oval(I,tip,(.005,.005,.007),pale,7)
        # Smaller foliose growth on the side of the patch.
        for _ in range(5):
            a=rn(.0,tau);u=rn(.25,1.074)*r
            x0=x+u*cos(a);y0=y+u*sin(a);z0=height(x0,y0)
            r0=rn(.066,.161)
            B=T(x0,y0,z0-.049,a)@R(rn(-.122,.193))
            ang=np.linspace(0,tau,43,endpoint=False)
            contour=[(1+.095*sin(5*t+1.233)+.057*cos(3*t)+rn(-.041,.053)) for t in ang]
            for h,fac in [(.079,.63),(.112,.919),(.16,1.107)]:
                grid([[B@V((rho*d*fac*r0*cos(t),rho*d*fac*r0*sin(t),h*f+rho*(.005*cos(8*t)+.01*sin(3*t)))) for d,t in zip(contour,ang)] for rho,f in [(.113,0.),(.122,.636),(.45,.846),(.981,1.03),(1.0,1.054),(.913,1.084),(.645,1.007),(.012,.98)]],stone,True,True)
    finish('146 / Patch reef • branches and plates')
def school():
    # Small coastal fish, sized for a broadside length of 13–19 cm. Motion through real geometry.
    eye=mat('Lagoon • eyes','071717',.158,.177)
    iris=mat('Lagoon • iris','ac9b57',.356,.34)
    belly=mat('Lagoon • belly','70adb0',.229,.496, 'b4c6a5',(111,137,121),.00025)
    sides=mat('Lagoon • flank','176d75',.352,.41,'6da4a1',(159,193,153),.0003)
    back=mat('Lagoon • back','1d4043',.297,.427,'366671',(191,168,137),.00032)
    fin=mat('Lagoon • fins','909d48',.482,.192,'617c5a',(18,19,25),.00015)
    # Relaxed ovals at different depths, kept inside the open water bay and clear of pilings.
    local=random.Random(454)
    for j in range(6):
        start(I)
        length=local.uniform(.8,1.12)
        rows=[(-.061,.003,.007),(-.049,.004,.007),(-.037,.006,.011),(-.025,.009,.017),(-.012,.012,.021),(.003,.0125,.022),(.019,.012,.020),(.036,.009,.015),(.046,.006,.009),(.053,.002,.002)]
        def at(f,a):return (f[0],cos(a)*f[1],sin(a)*f[2])
        for k in range(16):
            a=k*pi/8
            grid([[at(f,a+b)for f in rows]for b in [0,pi/8]],back if 1<=k<=6 else belly if 9<=k<=14 else sides,True,False,True)
        for s0 in (-1,1):
            oval(I,(.036,.0088*s0,.005),(.0035,.0018,.0035),iris,10)
            oval(I,(.036,.0101*s0,.005),(.0026,.0015,.0026),eye,10)
            grid([[(.015,.012*s0,-.002),(.011,.012*s0,-.007)],[(-.012,.022*s0,-.011),(-.004,.016*s0,-.013)]],sides)
            # Forked tail, dorsal fin and ventral keel. Cross section tapers away from the body.
            grid([[(-.061,0,0),(-.057,0,.007*s0)],[(-.074,.001,0),(-.076,.002,.015*s0)],[(-.084,.002,.012*s0),(-.099,.004,.023*s0)]],fin)
            grid([[(x,0,s0*h)for x,h in [(.009,.021),(-.019,.018),(-.04,.009)]],[(x,.001,s0*h)for x,h in [(-.005,.028),(-.033,.025),(-.048,.018)]]],sides)
        o=finish('146 / Shoal • '+str(j+1))
        o.scale=(length,)*3
        k0=o.shape_key_add(name='Trim')
        k=o.shape_key_add(name='Tail beat')
        for pt in k.data:
            x,y,z=pt.co
            pt.co.y+=.024*max(0,min(1,(-x+.006)/.103))**2
        k.slider_min=-1
        for frame in range(1,2430,4):
            k.value=.91*sin(frame*.616+j)
            k.keyframe_insert('value',frame=frame)
        o.rotation_mode='QUATERNION'
        prev=None
        for frame in range(1,2471,11):
            t=(frame-527)/24
            a0=1.363+(j-2.5)*.241+t*(.291+.016*j)
            b0=.854+.073*j
            p=V((-6.115+.083*j+b0*cos(a0),3.531+.76*b0*sin(a0),-2.664-.104*j+.041*cos(a0*2+j)))
            yaw=atan2(.76*cos(a0),-sin(a0))
            q=(H.to_quaternion()@T(a=yaw).to_quaternion()@R(.112*sin(a0*2+j),'Y').to_quaternion())
            if prev is not None and prev.dot(q)<0:q.negate()
            prev=q
            o.location=H@p;o.rotation_quaternion=q
            o.keyframe_insert('location',frame=frame);o.keyframe_insert('rotation_quaternion',frame=frame)
group("146  /  Below the lounge")
glass_bottom()
school()
