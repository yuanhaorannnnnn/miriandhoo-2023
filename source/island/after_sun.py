"""End of the day on the two boardwalks.
Submerged luminaires and warm courtesy lights are part of the houses. No projected scenery.
"""
group("Island  /  Blue hour")
def slipped_light(name,shade,strength):
    m=mat(name,shade,.326,emit=strength)
    # Fine fixtures are sampled indirectly. Avoid a separate light-tree node for each sliver.
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
path_led=slipped_light("Courtesy strip / 2400 K","ffb66b",28.71)
eave_led=slipped_light("Valance / 2800 K","ffb467",9.82)
pool_led=slipped_light("Submerged blue / ceramic","465dff",7.91)
def profiles():
    start(N)
    for p,q in rail_guides:
        beam(p-V((0,0,.043)),q-V((0,0,.043)),.065,.031,path_led)
    for p,j in ((W[63],63),(W[136],136)):
        t=(W[j+2]-W[j-2]).normalized();across=V((-t.y,t.x))
        pos=p+across*3.173
        C=T(*pos,Z,atan2(t.y,t.x))
        angles0=np.linspace(-.917,pi+.917,64)
        pipe([(2.918*cos(a),2.918*sin(a),.018)for a in angles0],.031,path_led,C,9)
        for x in (-1.217,1.217):
            for y in (-.493,1.401):cyl((x,y,1.341),.036,1.939,eave_led,10,C)
        glow(N,(*pos,Z+1.788),143.,(1.,.663,.314),.49)
    lighting_elements.append(finish('Jetty / Recessed ribbon of light'))
    start()
    for x0,x1 in [(-7.858,-4.372),(-4.221,-.672),(-.458,3.756),(4.0,7.79)]:
        box(((x0+x1)*.5,7.219,2.821),(x1-x0,.036,.043),eave_led)
    box((3.536,10.35,-.131),(8.101,.008,.031),pool_led)
    for x in (.269,2.425,4.732,7.093):
        rod((x,10.378,-.334),(x,10.38,-.334),.048,pool_led,26)
    for x in (-7.361,-4.988,-2.134,1.72,4.37,6.85):
        box((x,.091,-.242),(.347,.026,.037),eave_led)
    strip=finish("Afterglow / House lights • 146")
    strip.matrix_world=H
    lighting_elements.append(strip)
    for i,B in enumerate([v for row in water_transforms for v in row]):
        k=relative_copy(strip,B,coll,"Afterglow / House lights "+str(i+1))
        lighting_elements.append(k)
profiles()
def ceramics():
    # The marine fittings are just below the niche lip. Their reflected light
    # reaches the water and the roof via the same surfaces as the daylight.
    for j,B in enumerate([H]+[a for poolrow in water_transforms for a in poolrow]):
        u=1.0 if not j else .725+.269*cos(j*1.87)
        spray=softbox(B,(3.938,10.624,-.482),(3.925,11.718,-1.069),6.74,.381,327.7*u,(.119,.123,1.0))
        spray.name='Pool wash / '+str(j+1)
        spray.visible_transmission=False
        spray.visible_glossy=False
        lightobjects.append((spray,327.7*u))
        # A glancing downlight keeps the paired daybeds distinct after sunset.
        wash=softbox(B,(-3.89,7.136,2.863),(-3.81,9.264,.23),2.791,.219,128.41*u,(1.,.583,.298))
        wash.visible_transmission=False
        wash.name='Canopy wash / '+str(j+1)
        lightobjects.append((wash,128.41*u))
        wash2=softbox(B,(2.176,7.414,2.865),(2.809,7.623,.0),6.72,.351,81.1*u,(1.,.554,.253))
        wash2.visible_transmission=False
        lightobjects.append((wash2,81.1*u))
        # Warm lintel wash on the curved slats and the walking edge.
        glow(B,(-2.739,.386,2.306),37.4*u,(1.,.534,.267),.434)
    for x in (.269,2.425,4.732,7.093):
        light=glow(H,(x,10.39,-.334),1.198,(.067,.567,1.),.073)
    # A little light above the rolled membrane over the pier; the source
    # is shielded by the radial ribs and does not appear as a glowing point.
    for i in (-1,1):
        for y in [-6.991,-.022,7.376]:
            warmspot(arrival,(i*4.041,y,.729),(i*1.861,y+.104,4.853),127.2,(1.,.736,.496),.271,1.29)
    for i in range(0,len(E)):
        p=E[i]+unit(angles[i])*(-.126 if i%2 else 2.68)
        glow(N,(*p,Z+.327),10.36,(1,.638,.315),.134)
    for j,B in enumerate(beachanchors):
        if j%5!=3:glow(B,(0.,4.076,1.252),29.67,(1,.539,.195),.491)
    for k in range(2,len(W)-2,5):
        p=W[k]
        glow(N,(*p,Z+.288),23.69,(1.,.688,.436),.13)
ceramics()
switch_lights('noon')
