"""Room fixtures. Plausible generic hospitality fittings, reconstructed in metres.
No private data or proprietary fonts, logos or labels.
"""
def lettering(B,text,size,ma,label='146 / Key legends'):
    data=bpy.data.curves.new(label,'FONT')
    data.body=text;data.align_x='CENTER';data.align_y='CENTER'
    data.size=size;data.extrude=.000035;data.materials.append(ma)
    data.resolution_u=4
    ob=obj(label,data);ob.matrix_world=H@B
    return ob
def landline():
    softblack=mat("ABS • handset","111315",.328,.026,"1b1e20",(142,160,142),.000032)
    bonekey=mat("ABS • keys","b6b3ac",.392,0,"e3e1d8",(354,370,320),.000023)
    dial=mat("ABS • dimples","343535",.425)
    start(H)
    # Anchor four rubber pads to the suspended table. A rigid ramp under the keys.
    B=T(.172,3.218,.6095,.118)
    for i in (-1,1):
        for j in (-1,1):cyl((.089*i,.071*j,.0021),.009,.0042,softblack,16,B)
    fillet(B,(0,0,.014),(.219,.176,.02),.007,softblack)
    D=B@T(0,0,.026)@R(-.149)
    fillet(D,(0,0,0),(.215,.172,.021),.007,softblack)
    fillet(D,(-.038,-.015,.0102),(.112,.113,.0048),.003,dial)
    fillet(D,(-.038,-.056,.013),(.093,.022,.002),.0015,alabaster)
    lettering(D@T(-.038,-.056,.01406,pi),'146',.013,umber)
    for j in range(4):
        for i in range(3):
            x=-.038+(.027*(1-i)); y=-.032+.0205*j
            fillet(D,(x,y,.0155),(.0238,.0169,.0067),.0029,bonekey)
            lettering(D@T(x,y,.01888,pi),'123456789*0#'[3*j+i],.011,softblack)
    for j in range(3):
        for i in range(2):
            x=-.067+.054*i; y=.044+j*.0121
            fillet(D,(x,y,.012),(.048,.0096,.0053),.002,softblack if j!=2 else dial)
            cyl((x+.018,y,.0148),.00132,.00061,carmine if j==1 else carbon,10,D)
    for ys in (-1,1):
        fillet(D,(.064,.055*ys,.018),(.066,.049,.022),.009,dial)
        fillet(D,(.064,.0615*ys,.039),(.051,.052,.033),.013,softblack)
    # Curved bridge, ridge moulding and handset return cable.
    pipe([(.064,t,.044+.012*(1-(t/.069)**2))for t in np.linspace(-.07,.07,31)],.0144,softblack,D,16)
    for i in (-1,1):
        pipe([(.064+i*.0127,t,.050+.012*(1-(t/.069)**2)) for t in np.linspace(-.052,.052,24)],.0009,dial,D,8)
    lead=spline([(.076,-.072,.041),(.087,-.101,.025),(.119,-.103,.012),(.126,-.075,.005)],7)
    lead=lead+[V((.126+.0057*sin(a),-.075+.127*a/(tau*20),.00764+.00566*cos(a)))for a in np.linspace(.05,20*tau,310)]
    lead+=spline([(.126,.052,.013),(.12,.073,.018),(.108,.072,.011),(.098,.067,.009)],6)
    pipe(lead,.00168,softblack,B,7)
    # Tiny adhesive feet on the second bedside and supports at the partition.
    for x in (.191,3.109):
        for i in (-1,1):box((x+.19*i,2.879,.38),(.044,.038,.32),walnut)
        box((x,2.925,.568),(.459,.122,.025),ebony)
    finish("146 / Nightstand telephone and bracket")
def shower_shelf():
    bottle_a=mat("Shower • translucent tea","594322",.249,0,"9a753d",(22,22,2.1),.00011)
    bottle_b=mat("Shower • sage","9aab96",.26,0,"b0c5ba",(18,18,3.3),.00014)
    band=mat("Shower • matte label","e8e6d8",.466)
    start(H)
    # Slotted metal tray fixed to the wall below the rain head. No claim of a specific product.
    x=5.943;y=1.603;z=1.024
    for sign in (-1,1):
        rod((x+.174*sign,1.502,z-.038),(x+.174*sign,y+.065,z-.038),.009,steel,18)
        rod((x+.174*sign,1.502,z-.038),(x+.174*sign,1.528,z-.038),.028,zinc,28)
        rod((x+.174*sign,y+.065,z-.038),(x+.174*sign,y+.065,z+.026),.005,steel,14)
    rod((x-.174,y+.065,z+.026),(x+.174,y+.065,z+.026),.005,steel,14)
    fillet(I,(x,y,z-.021),(.38,.164,.018),.005,basalt)
    for i in range(17):box((x-.166+.021*i,y,z-.012),(.003,.142,.0014),steel)
    for i,label in enumerate(('WASH','RINSE','SOAP')):
        B=T(x+(i-1)*.099,y,z-.0113,(-.078,.11,-.176)[i])
        ma=[bottle_a,bottle_b,brume][i]
        lathe((0,0,0),[(0,0),(.028,0),(.034,.005),(.034,.123),(.033,.133),(.023,.143),(.012,.148),(.01,.154),(0,.154)],ma,42,B)
        lathe((0,0,0),[(.0341,.022),(.0343,.023),(.0343,.111),(.0341,.112)],band,45,B)
        for z0 in [.029,.104]:cyl((0,0,z0),.03448,.0014,gold,44,B)
        lettering(B@T(0,.03456,.071,pi)@R(pi/2),label,.008,umber,'146 / Toiletries')
        cyl((0,0,.151),.0153,.021,carbon,23,B)
        cyl((0,0,.167),.0059,.02,steel,18,B)
        fillet(B,(0,.012,.175),(.022,.055,.009),.004,carbon)
        cyl((0,.034,.171),.003,.009,carbon,12,B)
    # Actual mixer mounts and flexible hose connectors, previously missing under the rail.
    for zz in (.847,1.984):
        rod((7.683,1.991,zz),(7.801,1.991,zz),.0094,silver,18)
        rod((7.773,1.991,zz),(7.796,1.991,zz),.024,steel,24)
    rod((7.685,1.991,1.738),(7.685,2.055,1.738),.022,silver,24)
    rod((7.701,1.725,1.246),(7.797,1.725,1.246),.0213,silver,24)
    rod((7.775,1.725,1.246),(7.791,1.725,1.246),.041,steel,24)
    finish("146 / Shower shelf, valves and dispensers")
group('146  /  Service details')
landline();shower_shelf()
