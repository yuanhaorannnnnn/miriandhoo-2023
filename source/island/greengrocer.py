"""Quiet variations at the pass. The crate and contents are built in local metres."""
market_tints=[]
for label,variants in [
    ('Citrus', [("3d5c12","a3b52c"),("506d12","93a732"),("617419","bfbb29")]),
    ('Mango',[("cc6617","eeae37"),("d5851f","e8a629"),("a76d1e","edb650")]),
    ('Tomato',[("8a160d","cf3b1c"),("a42915","d74824"),("7a1008","ad2614"),("c54416","dc5e29")]),
    ('Kaffir',[("2a4927","708045"),("36471d","a7ac4f")])]:
    family=[]
    for k,(a,b) in enumerate(variants):
        fm=mat('Market '+label+' / '+str(k+1),a,.337,0,b,(56,52,46),.000097)
        bs.inputs['Coat Weight'].default_value=.222
        bs.inputs['Coat Roughness'].default_value=.257
        family.append(fm)
    market_tints.append(family)
stem_green=mat("Market / calyx","37531e",.726,0,"677934",(371,391,428),.000116)
split_palm=mat("Market / split palm","396827",.627,0,"68913a",(61,93,93),.000093)
produce_starts=[]
def fresh_one(B,j,r,h,n,lot):
    # Slightly asymmetrical lobes meet under a five- or six-pointed calyx.
    tint=lot.choice(market_tints[j]);tomato=j==2
    chin=lot.uniform(.78,1.23)
    m=lot.choice((5,6,7))
    def pt(u,v):
        c=cos(u);s=sin(u)
        cheek=.026*cos(m*v+.31*s)*abs(s)**1.5+(.012 if tomato else .019)*sin(2*v+.5*s)
        d=r*(1+cheek)*c**(.795 if tomato else .966)
        z=h*(s-(.203 if tomato else .067)*exp(-(c/.346)**2)*s)
        z+=.028*h*c*sin(2*v+.273)
        return B@V((d*cos(v)+s*r*(.079 if j==1 else .007),.926*d*sin(v),z))
    ring=np.linspace(0,tau,n,endpoint=False)
    grid([[pt(u,v)for v in ring]for u in np.linspace(-pi/2+.0005,pi/2-.0005,14 if tomato else 10)],tint,True,True)
    if tomato:
        height=h*.792
        rod((0,0,height-.001),(-.0024,.0009,height+.0098),.0025,stem_green,9,B,.0014)
        for a in range(m):
            C=B@T(a=tau*a/m)
            length=lot.uniform(.013,.022)
            grid([[C@V((length*t,.00354*(.073+sin(pi*t)**.67)*v,.0039*(1-v*v)+height+.0029+.0045*sin(t*1.59)+.0017*cos(3*t*chin+v))) for v in (-1,0,1)]for t in np.linspace(.018,1,6)],stem_green)
    else:
        rod((.003 if j==1 else 0,0,h*.908),(.004,.001,h*1.022),.0021,stem_green,7,B,.0019)
    if lot.random()<.141 and j!=2:
        for i in range(2):
            C=B@T(.003,0,h*.956,a=lot.uniform(.0,6.27))
            grid([[C@V((.021*t,.006*(.076+sin(pi*t))*u,.005*(1-u*u)*t+.0043*sin(pi*t)+.001)) for u in (-1,0,1)]for t in np.linspace(.0,1,7)],split_palm)
def crate(B,w,d,scale,kind):
    # Keep station ordering and downstream seed stable across style changes.
    lot=random.Random(round((B.translation.x+14)*1000))
    picks=[]
    for k in [0,1]:
        xx=np.arange(-w/2+scale+k*.044,w/2-scale+.018,scale*2.044)
        yy=np.arange(-d/2+scale+k*.023,d/2-scale+.016,scale*2.102)
        for x in xx:
            for y in yy:
                U(-.011,.011);s0=U(.84,1.044);s1=U(.82,1.21)
                picks.append((k,s0,s1,food_rng.random()*tau,food_rng.uniform(-.3,.3)))
    baseindex=len(verts)
    take,settle=place_on_surface()
    f=take()
    box((0,0,.009),(w,d,.018),oak)
    settle(f,move=False)
    for sign in [-1,1]:
        box((sign*w/2,0,.063),(.016,d,.128),woodseat)
        for j in (0,1,2):
            box((0,sign*d/2,.027+j*.042),(w+.036,.016,.037),oaklight)
            for u in [-1,1]:
                rod((u*(w*.5-.003),sign*(d/2+.007),.028+j*.042),(u*(w*.5-.003),sign*(d/2+.009),.028+j*.042),.00221,zinc,11)
    # Bases occupy a close rectangular bed, the second layer sits in the wells.
    nx=round((w-.016)/.087);ny=4
    dx=(w-.025)/nx;dy=(d-.022)/ny
    for k in range(3):
        for ix in range(nx-k):
            for iy in range(ny-k):
                if k==2 and (lot.random()>.46 or ix==0):continue
                x=dx*(ix-(nx-k-1)*.5)+lot.uniform(-.0018,.0018)
                y=dy*(iy-(ny-k-1)*.5)+lot.uniform(-.0018,.0018)
                _,s0,s1,a,t=lot.choice(picks)
                r=min(dx,dy)*.46*min(1.014,s0+.072)
                h=r*(.99 if kind==2 else 1.08)*(.74+.26*s1)
                mark=take()
                fresh_one(T(x,y,.04,a)@R(t)@R(lot.uniform(-.27,.264),'Y'),kind,r,h,(29 if kind==2 else 20),lot)
                settle(mark,gap=.000046,exact=True)
                produce_starts.append((mark[0],len(verts),baseindex))
    # Transform only the crate constructed above. Its contents retain the measured seats.
    verts[baseindex:]=[B@V(p)for p in verts[baseindex:]]
