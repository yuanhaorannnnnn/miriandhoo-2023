"""The two pale roof areas visible behind the restaurants on brochure p.6.
The layout is based on the overhead; screens, service doors and gardening are inferred.
"""
group("Garden court  /  Arrival to Hawker")
courtseed=rng.getstate()
rng.seed(211208)
def annex():
    B=loc(352.55,283.09,1.796)
    w=14.214;d=17.91
    clean_rectangle(B,(-w/2-.397,w/2+.337,-d/2-.34,d/2+.32))
    start(B)
    box((0,0,1.851),(w,d,3.811),servicewall)
    box((0,0,.114),(w+.159,d+.177,.276),cinder)
    box((0,0,3.795),(w+.546,d+.541,.193),slab)
    for i in [-1,1]:
        box((i*(w/2+.134),0,3.928),(.197,d+.574,.431),cement)
        box((0,i*(d/2+.138),3.924),(w+.382,.213,.423),servicewall)
        box((0,i*(d/2+.013),3.393),(w+.354,.261,.067),teakcut)
        for j in range(4):
            x=-4.544+j*2.688
            box((x,i*(d/2+.027),2.577),(1.992,.068,.627),serviceglass)
            for k in range(6):box((x,i*(d/2+.075),2.296+k*.107),(2.023,.109,.039),hardware)
    # Open timber slats on the landward return and recessed staff bays.
    for bay in range(5):
        y=-7.118+bay*3.568
        A=T(-w/2-.036,y,.0,pi/2)
        box((0,.0,3.165),(3.574,.543,.146),nearlyblack,A)
        for j in [-1,1]:
            box((j*1.677,.016,1.611),(.114,.317,3.252),oak,A)
            for k in range(3):
                box((j*1.677,.193,1.511+.092*k),(.146,.052,.041),carbon,A)
        if bay==2 or bay==4:
            for j in [-1,1]:
                box((j*.491,.069,1.286),(.982,.086,2.522),walnut,A)
                box((j*.482,.125,1.717),(.851,.047,.776),serviceglass,A)
                for m in range(7):box((j*.486,.151,.181+m*.143),(.861,.021,.019),teakcut,A)
                rod((j*.089,.197,.871),(j*.089,.197,1.313),.017,steel,9,A)
                for z in (.923,1.274):rod((j*.089,.109,z),(j*.089,.196,z),.012,steel,7,A)
            box((0,.307,.082),(2.304,.774,.199),coralstone,A)
            box((1.311,.109,1.583),(.181,.131,.298),walnut,A)
            box((1.31,.177,1.581),(.127,.011,.174),steel,A)
        else:
            box((0,.025,1.747),(2.819,.104,2.141),serviceglass,A)
            for j in range(24):
                C=A@T((j-11.5)*.117,.171,1.683,.53)
                box((0,0,0),(.054,.098,2.422),woodseat,C)
            box((0,.241,.287),(2.914,.553,.657),cement,A)
            box((0,.236,.619),(2.991,.603,.079),servicewall,A)
        for j in range(12):
            box((.261*(j-5.5),.237,3.018),(.075,.772,.133),oaklight,A)
        cyl((0,.221,2.887),.097,.16,carbon,15,A)
        cyl((0,.221,2.809),.075,.009,cove,14,A)
    finish("Low court / Timber shades and ventilators",.0034)
    start(B)
    for x in [-4.33,-2.946,-1.565,.0,1.41,2.81,4.23]:
        box((x,-4.612,4.253),(1.149,2.977,.612),zincroof)
        box((x,-4.612,4.561),(1.026,2.831,.027),carbon)
        for y in [-5.41,-3.961]:
            cyl((x,y,4.574),.439,.032,hardware,22)
            for j in range(10):
                C=T(x,y,4.587,j*tau/10)
                beam((0,0,0),(.43,0,.004),.017,.018,steel,C)
        pipe([(x,-4.,4.312),(x,-2.516,4.232),(x,-2.284,4.033),(x,0,4.029)],.049,steel,n=6)
    finish("Low court / Plant")
    for bay in (0,1,3):
        y=-7.118+bay*3.568
        for j in range(6):
            C=B@T(-7.432,y+(j-2.5)*.442,.607,U(.0,6.28))
            brush_in(C,pick(["Littoral shrub / 1","Littoral shrub / 2","Screw pine / 1"]),U(.44,.693),"Low court / Planters")
    return B
annex()
def palmsquare():
    # Projected groups of palms and low crowns shade the kiosk and lead to the restaurant.
    for index,(u,v,shape,k) in enumerate([
        (317.11,269.58,'Coconut / 3',1.14),(332.79,274.97,'Coconut / 2',1.078),
        (331.574,275.761,'Coconut / 1',.813),(322.21,287.718,'Calophyllum / 2',1.147),
        (334.487,285.76,'Coconut / 1',.913),(319.62,280.36,'Calophyllum / 4',1.004),
        (336.531,292.411,'Coconut / 3',.866),(315.438,297.91,'Coconut / 1',.916),
        (311.257,279.827,'Coconut / 3',1.004),(308.145,286.71,'Coconut / 2',.921),
        (348.332,295.57,'Calophyllum / 3',.911),(368.031,282.186,'Coconut / 1',.927)]):
        p=V(xy(u,v))
        if level(p,trail_d)<2.01:continue
        brush_in(N@T(*p,level(p)-.103,U(.0,tau)),shape,k,"Plaza / palms and sea almond")
        if not index%4:continue
        for n in range(15):
            q=p+unit(tau*n/15)*U(.388,2.337)
            if level(q,trail_d)<1.911:continue
            C=N@T(*q,level(q)-.085,U(.0,tau))
            brush_in(C,pick(["Littoral shrub / 1","Littoral shrub / 5","Screw pine / 1"]),U(.497,.946),"Plaza / sea lettuce")
    for j in range(37):
        u=315.16+U(-.256,.197)+j*.559;v=296.321+U(-.842,.308)
        q=V(xy(u,v))
        if level(q,trail_d)>1.782:
            brush_in(N@T(*q,level(q)-.029,j*.971),pick(["Littoral shrub / 2","Littoral shrub / 4","Screw pine / 1"]),U(.577,1.143),"Hawker / Back garden")
    for j in range(24):
        q=V(xy(348.03+U(-.442,.419),296.634+j*1.264))
        if level(q,trail_d)>2.17:
            brush_in(N@T(*q,level(q)-.021,j*1.797),pick(["Littoral shrub / 1","Screw pine / 2","Screw pine / 1"]),U(.533,1.076),"Plaza / Verandah")
    # The back wall of Island Kitchen is a shaded return, with two entrance bays.
    start(P)
    for x in np.linspace(-20.43,20.41,16):
        box((x,-7.98,2.144),(1.881,.166,.926),serviceglass)
        for k in range(8):
            box((x,-8.118,1.762+.108*k),(1.923,.125,.053),hardware)
        for k in [-1,1]:
            box((x+k*.988,-8.052,2.145),(.077,.206,1.021),walnut)
        box((x,-8.061,2.734),(2.166,.633,.105),woodseat)
    for j in (-19,-7.832,8.715,17.585):
        p=V((j,-8.311,1.632))
        box(p,(.178,.175,.313),carbon)
        box((j,-8.409,1.632),(.127,.018,.296),cove)
    finish("Island Kitchen / Rear shades",.002)
palmsquare()
still("161 Across to the lobby",N,(*spine[128],3.353),(*spine[135],3.341),27,(0,-.025))
still("162 Through the palms",N,(*spine[140],3.381),(*spine[147],3.347),29,(0,-.043))
still("163 Yellow wood",N,(*spine[153],3.391),(*spine[140],3.318),31,(0,-.032))
rng.setstate(courtseed)

