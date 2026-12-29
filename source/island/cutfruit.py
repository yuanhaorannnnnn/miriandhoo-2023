"""Close-up detail. A cold tumbler, an incomplete ring of pulp and cut fruit."""
juice_pulp=fruitmat("Pulp / orange foam","ebad45","fff9c1",687,.358,.000022,.197)
pulp_red=fruitmat("Pulp / melon foam","cc3e34","ffc490",584,.364,.000032,.177)
seedlight=fruitmat("Seed / pale coat","e2ac5c","f7e9a0",320,.315,.00021,.114)
for m in [melonjuice,originjuice,watermelon,honeydew,pitaya,freshpine]:
    n0=next(p for p in m.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    # Millimetre scale wet cut. Colour bleed at the thin edge, with no screen layer.
    n0.inputs['Subsurface Weight'].default_value=.171 if m not in (melonjuice,originjuice) else .138
    n0.inputs['Subsurface Scale'].default_value=.00424 if m not in (watermelon,pitaya) else .00271
    n0.inputs['Coat Weight'].default_value=.242
    n0.inputs['Coat Roughness'].default_value=.094
def fresh_glass(B,m):
    pulp=juice_pulp if m is originjuice else pulp_red
    rand=random.Random(12 if m is originjuice else 13)
    f=rand.uniform
    # Bubbles cling to the meniscus, most often in small arcs away from the spout.
    for i in range(157):
        angle=f(.211,2.464) if i<54 else f(2.747,4.423) if i<120 else f(.0,tau)
        r0=f(.000182,.00073)
        d=.031692-r0-f(.0,.0062)*rand.random()**2.512
        h=.07183+.000248*max(.0,min(3.,(d-.0299)*1623.))
        mm=B@T(d*cos(angle),d*sin(angle),h,angle)
        oval(mm,(.0,.0,.0),(r0,r0*.976,.721*r0),pulp if i%3 else optic,7)
        if r0>.000471 and i%2:
            oval(mm,(.0,.0,.55*r0),(r0*.699,r0*.714,r0*.334),m,6)
    for i in range(118):
        d=sqrt(rand.random())*.03067;angle=f(0,tau)
        v=f(.000133,.000625)
        mm=B@T(d*cos(angle),d*sin(angle),.071812,f(0,tau))
        oval(mm,(.0,.0,.0),(1.33*v,.41*v,.341*v),pulp if i%4==0 else m,6)
    # Very fine drops below the fill, on a low conical foot.
    for i in range(283):
        a=f(.0,tau);z=f(.0184,.0743);r=.03407+.00791*z
        D=B@T(r*cos(a),r*sin(a),z,a)
        v=f(.000218,.000667)
        oval(D,(0,.0,.0),(v*.512,v,v*f(1.,1.679)),optic,7)

def fruitplate(B):
    rand=random.Random(9818);f=rand.uniform
    # Stepped ranks, the cut faces rotated very slightly on a sloping plate.
    for j,material in enumerate([honeydew,freshpine,pitaya,watermelon]):
        C=B@T(-.062+.0416*j,f(-.009,.006),.0,-.1+.061*j)
        for k in range(3):
            rr=f(.0057,.006218)
            r1=f(.04071,.04536)
            h=f(.0351,.0438)+(.006 if j==3 else .0)
            D=C@T((k-1)*.012311,-.00471*k,f(.0017,.0046),f(-.036,.026))@R(-.135-.046*k,'Y')
            skew=f(-.167,.071)
            # A dome with slight scallops, a flat base and rounded cut arrises.
            def top(t):
                b=sqrt(max(.0,1.-t*t))
                a=b**1.417 if j in (2,3) else 1.-.22*t*t if j==1 else b**.461
                return .0033+h*a+.000866*sin(t*18+j)*sin(k*2.411+t*24)+t*h*skew*.346
            def line(t):
                z=top(t);width=rr+.000122*sin(11.3*t+j)+.000261*cos(7*t+k)
                w=.000727
                yz=r1*t
                return [D@V((x,yz,c))for x,c in [(-width+w,.0),(width-w,.0),(width,.000684),(width,z-w),(width-w,z),(.0,z+.000151),(-width+w,z),(-width,z-w),(-width,.000684)]]
            rows=[line(t)for t in np.linspace(-1.,1.,41)]
            grid(rows,material,False,True,True)
            for n,i in enumerate([0,-1]):
                add(rows[i],[tuple(range(9))[::-1 if n else 1]],material)
            for _ in range(48 if j==2 else 14):
                t=f(-.917,.947);z=f(.00141,top(t)-.0021)
                u=-rr if rand.random()<.793 else rr
                if j==2:oval(D,(u,r1*t,z),(.00047,.000551,.000971),seed,7)
                if j==3 and rand.random()<.37:
                    oval(D,(u,r1*t,z),(.00051,.000724,.00153),seed if rand.random()>.381 else seedlight,8)
            for n in range((13,17,34,18)[j]):
                t=f(-.935,.885);v=f(-rr*.86,rr*.86);z=top(t)+.00005
                if j==2 and n%3:
                    oval(D,(v,r1*t,z),(.000714,.000521,.000297),seed,7)
                elif j==3 and n%7==1:
                    oval(D,(v,r1*t,z),(.000646,.00137,.000422),seed if n==1 else seedlight,6)
                else:
                    r0=f(.000313,.000998)
                    oval(D,(v,r1*t,z),(r0,r0*.916,r0*.477),optic,6)

