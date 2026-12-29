"""On the beach between Hawker and the Pearl. Exterior shells with visible furnishings."""
remove('11',('Island Kitchen','Sunset Bar'))
group('Resort  /  Main pool')
deepcerulean=mat("Large pool • ceramic",'467d78',.383,0,'86b9b3',(17,14,.1),.0091)
refracted_light(next(t for t in nt.nodes if t.type=='VALTORGB'),tc,2.91,.297)
coralstone=mat("Limestone coping",'dbd4c2',.537,0,'f5efda',(8,7,6),.0034)
powder=mat("Oyster canvas",'e2ded0',.64,0,'fcf9ee',(103,91,174),.00051)
weave=mat("Pandanus • peeled",'775030',.409,0,'d4a365',(76,35,22),.0006)
scarlet=mat("Bougainvillea",'902a2a',.49,0,'d44535',(62,58,96),.0003)
reefblue=mat('Cabana • Baa blue','144961',.705,0,'387e94',(85,68,139))
def awning(B,r=1.548):
 cyl((0,0,1.311),.026,2.578,walnut,16,B)
 cyl((0,0,.114),.183,.227,slab,18,B)
 cyl((0,0,2.575),.054,.108,gold,16,B)
 for k in range(10):
  a=k*tau/10
  C=B@T(0,0,0,a)
  rod((0,0,2.524),(r,0,1.972),.011,zinc,8,C)
  rod((0,0,1.959),(r*.447,0,2.244),.0085,steel,8,C)
  grid([[C@V((r*(.007+.993*t)*(1+u*(cos(tau/10)-1)),r*(.007+.993*t)*u*sin(tau/10),2.562-t*.559-.051*sin(pi*u)*t-.073*sin(pi*t))) for u in np.linspace(0,1,9)] for t in np.linspace(0,1,8)],powder)
def wicker(B,big=False,m=weave):
 # Rounded rattan seat and upswept basket back
 r=1.017 if big else .407
 h=.214 if big else .459
 lathe((0,0,0),[(.56*r,.022),(.685*r,.034),(.963*r,h-.085),(.99*r,h-.037),(.95*r,h)],m,40,B)
 lathe((0,0,0),[(.924*r,h-.056),(r,h+.01),(.956*r,h+.082),(.816*r,h+.093),(0,h+.101)],scarlet if m is scarlet else linen,48,B)
 def vrt(t,k):
  a=t*pi*.691
  radius=r*(1-.043*cos(t*pi*1.46)+.102*k)
  return (radius*sin(a),-radius*cos(a),h-.111+k*(.551+.361*cos(t*pi*.921)))
 for j in range(26):
  rod(vrt(j/12.5-1,0),vrt(j/12.5-1,1),.0135,m,6,B)
 for j in range(16):
  pipe([vrt(t,j/15) for t in np.linspace(-1,1,45)],.0137 if j<15 else .024,m,B,6)
 if not big:
  fillet(B@T(0,-.226,h+.271,.022)@R(.269),(0,0,0),(.546,.144,.321),.061,powder)
 if big:
  for j in [-1,0,1]:
   fillet(B@T(j*.475,-.598+.136*abs(j),.514,j*.576)@R(.214),(0,0,0),(.53,.179,.488),.071,[textile,linen,reefblue][j+1])
calm=liquid_surface('Pool at the beach / still water',[(1.419,.0031,2.81),(7.1,.00117,1.896),(25.,.00061,1.227)],False,.224)
for n0 in calm.node_tree.nodes:
    if n0.type=='BSDF_REFRACTION' or n0.bl_idname=='ShaderNodeBsdfRefraction':
        n0.inputs['Color'].default_value=(.813,.976,.869,1.)
def poolcourt():
 start(P)
 # Shoreward deck and continuous pool lip
 box((0,.004,.048),(43.71,16.518,.122),slab)
 box((0,9.674,.139),(43.765,2.702,.162),coralstone)
 # Outdoor dining floor changes from dry boards to limestone near the pool.
 boardgroup=mill.getstate()
 for j in range(303):
  x=-21.843+(j+.5)*.1442
  shift=mill.uniform(-.448,.366)
  for lo,hi in [(4.103,6.051+shift),(6.051+shift,8.321)]:
   box((x,(lo+hi)*.5,.106),(.1401,hi-lo-.0025,.016),deckwood[mill.randrange(4)])
 mill.setstate(boardgroup)
 for j in (-1,1):
  box((j*16.573,15.119,.126),(10.558,8.289,.25),umber)
  for i in range(58):
   box((j*16.573,11.04+i*.143,.256),(10.518,.14,.048),pick(deckwood))
  box((j*11.289,15.103,.139),(.211,8.298,.281),slab)
  box((j*16.577,19.217,.117),(10.553,.18,.273),slab)
 box((0,15.037,-1.069),(22.65,8.376,.134),deepcerulean)
 for k in (-1,1):
  box((k*11.236,15.021,-.423),(.137,8.101,1.409),deepcerulean)
  box((0,15.109+k*4.092,-.488),(22.658,.168,1.392),deepcerulean)
 box((0,11.027,.136),(22.539,.143,.259),coralstone)
 box((0,19.142,.129),(22.588,.139,.256),coralstone)
 basin('Main pool / Ripples',P,(-11.187,11.187,11.076,19.109),.253,calm,.00123,348,128,.421)
 # descending entry at the western end and blue tile lane
 for i in range(6):box((10.976-i*.281,12.841,-.446-.086*i),(.291,3.5,1.142-.177*i),slab)
 for y in [11.278,18.871]:box((0,y,-.992),(22.361,.068,.036),oldmat('Indigo tile'))
 for i in range(51):box((i*.433-10.922,15.051,-1.001),(.004,7.823,.001),slab)
 for x in [-7.562,7.562]:
  for j in [-1,1]:
   C=T(x+j*.283,11.054,.229)
   pipe(spline([(0,-.613,.0),(0,-.61,.407),(0,-.456,.563),(0,-.127,.534),(0,.144,.328),(0,.194,.051),(0,.194,-.85)]),.021,steel,C)
 finish("Island Kitchen / Main pool, limestone edge",.0015)
 start(P)
 # Curving second basin / shallow shelf. Shape follows the pool photograph.
 top=[(-21.832,19.214),(-21.912,26.944),(-15.226,28.389),(-7.769,27.552),(2.863,24.663),(10.188,23.079),(14.938,22.172),(15.712,19.212)]
 contour=spline(top,9,False)
 for z,m in [(0.022,pooltile),(.183,calm)]:
  add([(*u,z) for u in contour],[tuple(reversed(range(len(contour))))],m)
 for a,b in zip(contour,contour[1:]):
  beam((*a,.089),(*b,.089),.146,.192,coralstone)
 for i,x in enumerate([-19.14,-15.897,-11.874]):
  y=[23.404,25.735,22.361][i]
  cyl((x,y,.297),1.563,.334,slab,66)
  cyl((x,y,.459),1.619,.094,coralstone,74)
 for j in range(4):
  cyl((-16.589,19.445,.005+.029*j),1.972-.266*j,.042+.027*j,slab,64)
 finish("Island Kitchen / Three reading islands")
 start(P)
 for i,x in enumerate([-19.14,-15.897,-11.874]):
  y=[23.404,25.735,22.361][i]
  wicker(T(x,y,.499,U(-.336,.444)),True)
 finish("Island Kitchen / Basket hoods and daytime cushions")
 start(P)
 for x in [-17.654,13.215,17.63]:
  awning(T(x,14.23,.301),1.496)
  for i in (-1,1):sunbed(T(x+.674*i,15.813,.279),False)
 for i in range(10):
  if i in (1,2,3):continue
  x=-19.173+i*4.258
  awning(T(x,8.011,.226),1.635)
  for y in [-.864,.864]:
   C=T(x+y,9.506,.209)
   for jj in [-1,1]:
    beam((jj*.29,-.788,0),(jj*.29,.714,.311),.028,.031,carbon,C)
    beam((jj*.29,.788,0),(jj*.29,-.714,.311),.028,.031,carbon,C)
   fillet(C,(0,.406,.343),(.693,1.195,.106),.046,linen,4)
   fillet(C@T(0,-.531,.539)@R(-.51),(0,0,0),(.696,.837,.105),.039,linen,4)
 finish("Island Kitchen / Shades and sun beds")
def gable():
 start(P)
 # black portal frames, open side facing Hawker, gallery rail, double height slot
 box((0,-5.54,1.713),(43.715,4.74,3.385),plaster)
 box((-5.617,-5.54,5.021),(32.481,4.74,3.295),plaster)
 for xx in [11.274,15.5,19.86]:
  box((xx,-7.583,5.189),(3.942,.124,3.114),oak)
  box((xx,-7.474,5.129),(3.417,.109,2.686),window)
 # The stair interrupts the mezzanine slab.
 for x0,x1,y0,y1 in [(-21.969,15.932,-7.936,3.965),(15.932,19.708,-7.936,-.394),(19.708,21.969,-7.936,3.965),(15.932,19.708,3.215,3.965)]:
  box(((x0+x1)/2,(y0+y1)/2,3.41),(x1-x0,y1-y0,.297),slab)
 for x in np.linspace(-21.65,21.65,11):
  for y in [-7.949,4.014,7.507]:
   box((x,y,3.423),(.294,.327,6.898),carbon)
   box((x,y,.171),(.321,.359,.144),steel)
  for k in [-1,1]:beam((x,0,8.652),(x,9.442*k,6.687),.256,.343,walnut)
  box((x,1.817,3.205),(.178,11.611,.226),carbon)
 for y in (7.516,-7.723):
  box((0,y,3.496),(43.737,.277,.336),carbon)
  box((0,y,6.953),(43.737,.347,.261),walnut)
 for z in [3.802,4.162,4.528]:box((0,3.939,z),(43.89,.111,.087),oak)
 for x in np.arange(-21.65,21.67,1.0825):box((x,3.947,4.079),(.045,.066,1.058),oak)
 # tapered eaves and folded shingle canopy
 for side in [-1,1]:
  for j in range(49):
   t1=j/49;t2=(j+1)/49
   rows=[]
   for t,h in [(t1,0),(t2,.043),(t2,-.016)]:
    width=22.712-1.482*t**4
    rows.append([(x,side*t*9.598,8.877-1.976*t+h) for x in [-width,width]])
   grid(rows,oldmat('Shingles • ironwood'),False,False,side<0)
 for x in [-21.848,21.848]:
  for i in np.arange(-7.67,-3.272,.089):box((x,i,1.723 if x>0 else 3.48),(.18,.061,3.444 if x>0 else 6.842),woodseat)
  for y in [1.286,4.309]:box((x,y,3.395),(.18,.18,6.773),walnut)
  if x<0:
   for z in [3.729,4.063,4.509]:box((x,-1.736,z),(.081,11.35,.083),oak)
  for y in ([] if x>0 else np.arange(-3.02,3.991,.924)):
   box((x,y,4.048),(.067,.075,1.027),oak)
 for x in np.arange(-21.292,21.32,3.109):
  if x>13.4:continue
  box((x,-3.062,1.67),(2.784,.167,2.923),oak)
  box((x,-2.912,1.776),(2.566,.145,1.573),slate)
  for j in [-1,0,1]:
   box((x+j*.806,-2.833,1.788),(.715,.019,1.477),window)
   box((x+j*.806+.387,-2.822,1.761),(.026,.087,1.496),steel)
  box((x,-2.862,2.519),(2.36,.162,.051),cove)
  box((x,-2.461,.732),(2.839,1.123,1.204),bench)
  box((x,-2.312,1.369),(2.94,1.227,.09),marble)
  if x<10:box((x,-3.064,4.976),(2.719,.179,2.537),maple)
 finish("Island Kitchen / Black frames and mezzanine")
 start(P)
 # round staircase visible through the open west elevation
 for j in range(23):
  z=.204+j*.148
  C=T(17.821,1.395,z,pi*1.628*j/22)
  box((1.097,0,0),(1.199,.439,.146),coralstone,C)
 for r in [.517,1.728]:
  grid([[(17.821+r*cos(a),1.395+r*sin(a),.139+a*3.374/(1.628*pi)+h) for a in np.linspace(0,1.628*pi,66)] for h in [-.112,1.085]],plaster)
  pipe([(17.821+r*cos(a),1.395+r*sin(a),1.221+a*3.374/(1.628*pi)) for a in np.linspace(0,1.628*pi,66)],.035,walnut)
 for x in np.arange(-19.34,20.612,3.234):
  for y in [.149,2.312,5.453]:
   if x>15.42 and y<4.132:continue
   if -13.4<x<-9.11 and y>4.:continue  # reserve the two-person bay in front of the sunset table
   cyl((x,y,.517),.065,.852,walnut,16)
   box((x,y,.882),(.938,.886,.082),maple)
   for k in [-1,1]:chair_at(T(x+k*.726,y,.113,pi*k/2),False,False)
   cyl((x,y,.944),.129,.041,creamware,24)
  for y in ([] if x>1 else [.172,2.626]):
   box((x,y,3.965),(1.192,.831,.789),oak)
   box((x,y+.425,4.37),(1.181,.069,.699),oak)
  for j in range(3):
   xx=x+U(-.54,.689);z=U(4.529,5.996)

   rod((xx,5.788,z),(xx,5.788,7.516),.008,carbon)
   lathe((xx,5.788,z),[(.012,-.178),(.084,0),(.019,.171)],emit,12)
 finish("Island Kitchen / Gallery outlook")
 for x in [-15,-5,5,15]:softbox(P,(x,4.716,3.044),(x,1.074,1.114),7.986,2.608,187,(1,.879,.694))
def rooftop():
    # The 2019 report locates Sunset on the Island Kitchen mezzanine.
    group('Resort  /  Sunset Bar')
    B=P@T(0,0,3.5585)
    start(B)
    box((23.905,-1.05,-.122),(4.012,11.544,.229),walnut)
    for j in range(84):box((23.907,-6.763+.137*j,.014),(4.036,.133,.041),pick(deckwood))
    for y in (-6.746,-3.012,4.589):
        box((22.048,y,-1.741),(.226,.272,3.533),carbon)
        beam((21.983,y,-2.135),(24.125,y,-.262),.147,.154,carbon)
    for sign in [-1,1]:
        y=5.692*sign-1.046
        for j in range(5):cyl((21.92+j*.986,y,.527),.022,1.057,carbon,10)
        rod((21.96,y,1.074),(25.898,y,1.074),.033,walnut,13)
    for j in range(14):rod((25.88,-6.748+.877*j,0),(25.88,-6.748+.877*j,1.086),.024,carbon,9)
    for z in (.164,.657,1.094):rod((25.881,-6.743,z),(25.881,4.662,z),.031,walnut,10)
    # Curved cane seating faces the ocean. West-facing cantilever remains open.
    for j in range(4):
        x=23.472;y=3.024-2.656*j
        for d in (-1,1):wicker(T(x-.241,y+.742*d,.043,-pi/2-.642*d),False,scarlet if j!=1 else weave)
        C=T(x+.573,y,.04)
        lathe((0,0,0),[(.329,.024),(.441,.138),(.454,.348),(.413,.401)],weave,36,C)
        cyl((0,0,.406),.406,.026,oaklight,42,C)
        lathe((0,0,.424),[(.086,0),(.072,.128),(.056,.142),(.004,.142)],cove,24,C)
    finish("Sunset Bar / Partly open terrace")
    start(B)
    box((13.146,-1.751,.506),(1.129,2.74,1.011),oak)
    box((10.298,-.791,.504),(5.109,.815,1.013),oak)
    box((10.347,-.791,1.061),(5.483,1.112,.095),marble)
    box((13.118,-1.683,1.061),(1.249,2.822,.095),marble)
    for x in np.arange(7.94,12.837,.091):box((x,-.368,.472),(.055,.1,.948),woodseat)
    for i in range(6):
        C=T(8.25+i*.851,.421,0,pi)
        for k in [-1,1]:
            for q in [-1,1]:rod((k*.224,q*.229,0),(k*.173,q*.173,.742),.026,walnut,8,C)
            rod((k*.227,-.198,.246),(k*.227,.198,.246),.016,steel,7,C)
        cyl((0,0,.795),.295,.105,scarlet,30,C)
    for i in range(2):
        box((10.621,-2.814,1.299+i*.374),(5.633,.511,.052),walnut)
        for j in range(35):
            x=8+j*.153+U(-.012,.012)
            lathe((x,-2.722+U(-.09,.079),1.327+i*.374),[(.035,.0),(.035,.144),(.014,.196),(.014,.283)],pick([tealbook,umber,jade,amberbar]),11)
    for x in [8.2,10.33,12.454]:
        rod((x,-.716,2.313),(x,-.716,4.816),.007,carbon)
        lathe((x,-.716,2.112),[(.231,.014),(.144,.123),(.061,.24)],weave,31)
        cyl((x,-.716,2.118),.113,.041,cove)
    # Visible games area on the upper level
    A=T(4.406,.006,.014)
    for sign in [-1,1]:
        for i in [-1,1]:
            box((sign*.514,i*1.127,.37),(.127,.131,.737),walnut,A)
        box((sign*.654,0,.765),(.119,2.598,.069),oak,A)
        box((0,sign*1.301,.765),(1.385,.107,.072),oak,A)
    box((0,0,.683),(1.389,2.69,.141),walnut,A)
    box((0,0,.757),(1.236,2.502,.022),felt,A)
    for i in range(4):
        for j in range(i+1):
            lathe(((j-i*.5)*.059,.342+.056*i,.798),[(.002,-.029),(.021,-.021),(.029,0),(.021,.021),(.002,.029)],pick([enamel,reefblue,scarlet,gold]),10,A)
    finish("Sunset Bar / Bottles, stools and games")
    for x in (11.5,17.4,21.2):softbox(B,(x,1.647,2.974),(x,-.171,.746),5.535,2.681,133,(1,.771,.573))
    still("50 Evening deck",B,(25.406,4.166,1.218),(22.284,-1.967,1.168),25,(0,-.066))
    still("56 Last table",B,(22.14,-3.078,1.25),(25.917,.618,1.16),25,(0,-.064))
creamware=milk
amberbar=mat("Amber • bottle","753108",.146,.42)
felt=spun('Green baize','0a534a','176e54',259)
poolcourt();gable();rooftop()
still('49 Pool islands',P,(-21.123,26.772,2.165),(-.241,17.779,1.937),28,(0,-.061))

