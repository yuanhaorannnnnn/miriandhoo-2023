"""Through the pass. Cold case, wire racks and local light behind the glass,
citrus against the screen and tinctures to the left of the cooking station.
The cabinet contents are illustrative. Preserve the kitchen circulation."""
Pass=K@T(0,1.97)
use('V  /  At the counter')
def cooking():
    aluminium=M('Caterer • brushed metal');dark=M('Black ash • sawn edge')
    trim=M('Satin aluminium')
    steel=M('Brushed stainless')
    black=basic('Chiller • dark surround','181917',.393,.469)
    liner=basic('Chiller • zinc liner','898c89',.461,.762)
    accent=basic('Chiller • side tube','cfe7f9',.286,Emission_Color=hexc('bfdae1'),Emission_Strength=3.77)
    accent.cycles.emission_sampling='NONE'
    panel=thin_glass('Chiller • laminated glass',(.92,.976,.952),1.531,.052, (.839,.899,.882))
    bottles=[
        basic('Chiller • mineral glass','406765',.118,.121,Transmission_Weight=.258,Coat_Weight=.824,Coat_Roughness=.176),
        basic('Chiller • dark green glass','19281a',.412,.01,Coat_Weight=.682,Coat_Roughness=.142),
        basic('Chiller • ginger beer','643411',.341,.021,Coat_Weight=.7,Coat_Roughness=.164)]
    paper=[basic('Card • mineral','c1dadb',.476),basic('Card • sugar','e8deba',.489),basic('Card • black tea','964b21',.531)]
    # Replace the blank fronted niche behind the counter. Rear surface y=-4.066.
    G=Pass@T(-3.635,-3.599,.0)
    start(G)
    box((0,-.334,1.02),(1.479,.073,2.039),liner)
    box((0,.031,.161),(1.463,.679,.321),steel)
    box((0,.378,.173),(1.408,.019,.241),black)
    for i in range(13):box((0,.392,.066+.018*i),(1.389,.014,.0086),aluminium)
    box((0,.027,2.069),(1.47,.712,.331),steel)
    box((0,.39,2.067),(1.415,.021,.212),black)
    for i in range(12):box((0,.413,1.972+.0174*i),(1.389,.018,.0081),aluminium)
    for sign in (-1,1):
        side=sign*.705
        box((side,.042,1.12),(.041,.663,1.674),liner)
        box((side,.081,1.098),(.049,.01,1.57),trim)
        box((side*.965,.312,1.106),(.008,.037,1.532),accent)
        for x in (.366,.026,.7):
            xx=sign*x
            if x==.366:
                for z in (.338,1.901):box((xx,.392,z),(.706,.066,.053),steel)
                continue
            box((xx,.397,1.122),(.047,.067,1.568),steel)
            box((xx+copysign(.021,sign),.434,1.122),(.009,.0074,1.561),trim)
        for z in (.997,1.442):
            rod((sign*.076,.416,z),(sign*.076,.494,z),.013,black,16)
        rod((sign*.076,.491,.985),(sign*.076,.491,1.454),.0169,trim,22)
        for z in (.761,1.518):box((sign*.704,.431,z),(.058,.015,.078),black)
    for z in (.327,.669,1.018,1.364,1.691):
        box((0,.031,z),(1.366,.596,.026),steel)
        box((0,.337,z+.014),(1.37,.011,.034),trim)
        for t in range(2):
            rod((-.68,.324,z+.046+t*.018),(.68,.324,z+.046+t*.018),.0036,trim,9)
        for x in (-.582,-.234,.234,.582):
            rod((x,.324,z),(x,.324,z+.066),.0034,trim,7)
    obj0=finish('Hawker / Chiller • compressor, rack and case',.00134)
    start(G)
    for sign in (-1,1):
        box((sign*.366,.404,1.122),(.637,.009,1.528),panel)
    case=finish('Hawker / Chiller • double doors',.002)
    start(G)
    rng=random.Random(18623);U=rng.uniform
    for i,z in enumerate((.34,.682,1.031,1.377,1.704)):
        for side in (-1,1):
            for j in range(6):
                for k in range(2):
                    if k==0 and U(0,1)<.2:continue
                    s0=side*(.095+j*.102+U(-.006,.006));y=.241-k*.111+U(-.007,.007)
                    tag=(i+(side+1)//2)%3
                    if i==4:
                        C=T(s0,y,z)
                        r=.036
                        lathe((0,0,0),[(.0,.001),(.024,.0),(.031,.007),(r,.016),(r,.118),(.032,.129),(.019,.132),(.0,.132)],paper[tag],18,C)
                        for zv in (.006,.126,.132):cyl((.0,.0,zv),.0311,.004,trim,17,C)
                        continue
                    C=T(s0,y,z,U(-.218,.47))
                    h=(.291,.257,.217)[tag]
                    lathe((0,0,0),[(r,h*a)for r,a in [(.0,.015),(.024,.0),(.032,.001),(.037,.023),(.037,.582),(.035,.629),(.016,.812),(.014,.94),(.016,.965),(.015,.989),(.0,.991)]],bottles[tag],21,C)
                    for hh in (.041,.089,.406):cyl((0.,0.,hh*h),.0374,.0022,bottles[tag],22,C)
                    cyl((0.,.0,.969*h),.016,.053*h,trim,18,C)
                    cyl((.0,.0,.347*h),.03754,.261*h,paper[tag],24,C)
                    for hh in (.241,.262,.426):cyl((0.,0.,hh*h),.03779,.00218,bottles[(tag+1)%3],23,C)
    finish('Hawker / Chiller • unlabelled bottles')
    for side in (-1,1):
        d=D.lights.new('Hawker / Chilled side light','AREA')
        d.energy=1.354;d.color=(.731,.911,1.0);d.shape='RECTANGLE';d.size=.046;d.size_y=1.538;d.spread=1.267
        o=obj('Hawker / Cabinet illumination',d)
        o.matrix_world=G@T(side*.666,.303,1.133,-side*.287)@R(pi/2)@R(side*pi/2,'Y')
        o.visible_camera=False
    # Subtly imperfect hood fronts: bends, rivets and the steel access seams.
    start(Pass)
    for x,w in [(4.174,5.686),(-6.534,2.813)]:
        for z in (2.156,2.539):
            box((x,-.287,z),(w-.012,.004,.014),steel)
        for u in np.linspace(x-w*.5+.009,x+w*.5-.009,6 if w>3 else 4):
            box((u,-.2867,2.345),(.0024,.003,.368),liner)
            for z in (2.183,2.522):rod((u,-.287,z),(u,-.282,z),.0051,trim,11)
        box((x+.29*w,-.287,2.318),(.213,.011,.057),liner)
        for i in range(4):
            rod((x+.29*w-.073+i*.046,-.294,2.318),(x+.29*w-.073+i*.046,-.272,2.318),.0131,black if i else M('Cooker / index'),16)
    finish('Hawker / Steel fascias • seams and controls',.000814)
cooking()
use('V  /  Standing and sitting')
preview('232 Half past one',Pass,(-5.894,2.364,1.519),(-2.328,-1.931,1.574),42,34,focus=5.252,fstop=8.531)
preview('233 From the pass',Pass,(-4.923,-.751,1.461),(-2.912,-2.904,1.211),43,34,fstop=5.658)
preview('234 Before the rush',Pass,(-6.289,2.173,1.435),(-5.849,-1.268,1.217),51,34,focus=2.296,fstop=8.631)
preview('235 Sea air',Pass,(6.481,-2.001,1.483),(4.589,.027,1.38),31,39,focus=1.77,fstop=8.4)
preview('236 While the sea is quiet',K,(-5.871,8.616,1.172),(-1.183,2.799,1.264),25,34,focus=5.85,fstop=11.3)
preview('237 From behind the blue chair',K,(-7.583,8.647,1.32),(-3.616,5.823,.984),38,34,focus=3.19,fstop=12.7)
