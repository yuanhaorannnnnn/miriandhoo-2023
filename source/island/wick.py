"""A small hurricane candle. Heights are local to the brass and wood base."""
# The shell is transparent at the rim. Its inner brightness follows the optical
# depth of the flame and the warm/cool zones above a charred cotton wick.
nozzle=node('TexCoord',-1136,481)
height0=node('SeparateXYZ',-941,493);link(nozzle,height0,0,'Object')
mapcurve(height0,bs,"Emission Color",[(.1204,(.006,.011,.051)),(.1508,(.031,.003,.0007)),(.124,(.035,.046,.164)),(.1262,(.762,.399,.058)),(.1322,(.935,.47,.064)),(.1388,(.728,.216,.016)),(.1452,(.526,.104,.005))],-588,172,2)
zmask=node("Math",-218,454);zmask.operation='MULTIPLY'
mapcurve(height0,zmask,0,[(.1204,0.),(.1507,.0),(.1237,.36),(.127,.715),(.1328,.968),(.1454,.644)],-576,491,2)
edge=node('LayerWeight',-1062,818)
mapcurve(edge,zmask,1,[(.017,.982),(.943,.0),(.524,.394)],-535,755,'Facing')
air0=node('BsdfTransparent',15,723)
shell0=node('MixShader',489,432)
link(zmask,shell0,0)
link(air0,shell0,1)
link(bs,shell0,2)
link(shell0,next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),0)
molten=mat("Beeswax / melted centre","df9622",.143,emit=.816)
carbonwick=mat("Wick / ember","531806",.689,emit=.723)
def small_flame():
    # A well in the wax and the small joint between the cotton and its burnt tip.
    lathe((0,0,.116),[(0,.0),(.013,.0),(.019,.0011),(.0208,.0026),(.018,.0023),(.006,.0026),(.002,.003)],molten,66)
    pipe(spline([(-.00035,.0,.116),(.00007,.0,.1192),(.0,.0,.1225),(.0009,-.0001,.1246),(.00158,.00035,.1257)],4),.00084,carbonwick,n=10)
    oval(I,(.00162,.00034,.12582),(.0009,.0008,.00086),fwick,12)
    rings=[]
    for t in np.linspace(.002,.998,56):
        z=.12067+.03026*t
        r=.009439*(1.-t)**1.186*(1.-exp(-6.533*t))**.663
        x=.00042+.00123*sin(4.489*t)-.0027*t**3
        y=.00033-.000813*t
        rings.append([V((x+r*cos(a),y+r*.875*sin(a),z)) for a in np.linspace(0,tau,31,endpoint=False)])
    grid(rings,fcore,True,True)
def fine_dew(C):
    # Condensation below the shoulders. Several larger drops begin to trail down.
    micro=random.Random(98371+round(C.translation.y*1000))
    for i in range(716):
        a=micro.uniform(.0,tau)
        z=micro.uniform(.024,.16)
        r=.041048-.086*max(.0,z-.157)
        ra=micro.uniform(.000138,.00047)
        q=C@T(r*cos(a),r*sin(a),z,a)
        oval(q,(.0,.0,.0),(ra*.611,ra,ra*micro.uniform(1.04,1.28)),optic,6)
    for i in range(12):
        a=micro.uniform(.0,tau)
        z=micro.uniform(.039,.123)
        q=C@T(.041066*cos(a),.041066*sin(a),z,a)
        r=micro.uniform(.000548,.001188)
        h=r*micro.uniform(2.4,5.8)
        profile=[]
        for t in np.linspace(.004,.996,14):
            u=r*sin(pi*t**.683)**.497*(1.-.772*t)
            profile.append([q@V((.718*u*cos(angle),u*sin(angle)+.00033*sin(3.14*t),h*t))for angle in np.linspace(.0,tau,9,endpoint=False)])
        grid(profile,optic,True,True)

