"""Hawker • fit to the beachfront elevation, show kitchen and table details."""
remove("09",("Hawker • folding","Hawker • porcelain"))
remove("15",("Hawker",))
group("Hawker  /  Sand terrace")
hrng=random.Random(96)
# Keep the established seaward posts. The side photograph implies a single
# dining bay, ~3.3 m from pass to front, not the old 5.45 m double bay.
advance=1.97
pass_frame=K@T(0,advance,0)
aqua=mat("Faded turquoise • lacquer","086478",.359,0,"32abb4",(12.,6.2,142.),.000076)
bs.inputs["Coat Weight"].default_value=.185
woodseat=measured("Sungkai • chair","plywood",(1.24,.212,.114),(.037,.31,.69),"653516","b16a34",.37,.00031,(.72,.17),.235)
woodside=measured("Sungkai • cross rail","wood_table_001",(.003,1.21,.76),(.466,.013,.021),"502412","955026",.379,.00044,(.272,.614),.193)
tabletop=[measured("Lacquered teak "+str(i),"plywood",(1.15,.012,.3),(.01,.533,.17),a,b,.319,.00036,(i*.416,.472),.351) for i,(a,b) in enumerate([("723615","bd722d"),("6d3616","be7d38"),("713916","bc6a27")])]
printink=mat("Black letters","282724",.78)
tea=mat("Oolong • amber","4c2309",.061)
mint=mat("Enamel • seafoam","b6d5d1",.221)
lemon=mat("Enamel • vanilla","fee7b7",.191)
rattan=mat("Palm • split cane","ae7840",.45,0,"dea673",(31,39,34),.00076)
news=mat("Placemat • rice paper","d9cab4",.65,0,"faf6eb",(70,90,100),.00047)
coffee=oldmat("Tea")
def chair_at(B,paint,sandy):
 m=aqua if paint else woodseat;rail=aqua if paint else woodside
 bottom=-.046 if sandy else -.006
 for k in [-1,1]:
  # wedge above seat and single rear diagonal. The front of a chair faces +Y.
  beam((k*.227,-.303,bottom),(k*.227,-.144,.689),.043,.045,m,B)
  beam((k*.227,.231,bottom),(k*.227,-.162,.467),.041,.049,m,B)
  beam((k*.227,-.149,.443),(k*.227,-.369,.834),.043,.048,m,B)
  beam((k*.227,.239,.435),(k*.227,.157,.66),.034,.034,m,B)
  box((k*.227,.019,.654),(.047,.39,.041),rail,B)
  box((k*.219,.003,.426),(.041,.442,.038),rail,B)
  # flush metal pins at the three-way suspension and the arm cap
  for y,z in [(-.162,.433),(-.155,.653),(.149,.648)]:
   rod((k*.244,y,z),(k*.252,y,z),.0051,zinc,9,B)
 box((0,.146,.118),(.469,.034,.042),rail,B)
 for j in [-1,1]:
  box((0,.182*j,.421),(.478,.051,.049),rail,B)
 box((0,.004,.453),(.494,.425,.026),rail,B)
 A=B@T(0,-.336,.784)@R(.391)
 box((0,0,0),(.438,.032,.113),rail,A)
def place(B,sandy,palette,n):
 for sig in (-1,1):
  for sign in (-1,1):
   x,y=sig*.379,sign*.474
   box((x,y,.34 if sandy else .364),(.068,.067,.779 if sandy else .724),woodseat,B)
  box((sig*.379,0,.683),(.057,1.002,.078),woodside,B)
  box((0,.474*sig,.676),(.808,.06,.089),woodside,B)
 for i in range(4):
  box(((i-1.5)*.219,0,.746),(.21837,1.12,.048),tabletop[(i+2*n)%3],B)
 for i in (-1,1):
  C=B@T(i*(.721+U(-.038,.055)),U(-.061,.046),0,i*pi/2+U(-.096,.096))
  chair_at(C,palette==i,sandy)
def vessel_mug(B,m,filled):
 lathe((0,0,0),[(0,.004),(.029,.002),(.032,.002),(.034,.005),(.0341,.006),(.03438,.008),(.035,.011),(.0408,.085),(.041,.087),(.0415,.089),(.039,.091),(.037,.089),(.033,.018),(.025,.009),(0,.009)],m,48,B)
 lathe((0,0,0),[(.041,.087),(.042,.0885),(.041,.091),(.038,.091),(.037,.089)],carbon,72,B)
 pipe(spline([(.04,0,.079),(.056,0,.079),(.068,0,.071),(.066,0,.049),(.058,0,.039),(.034,0,.027)],6),.0044,m,B,n=9)
 if filled:
  lathe((0,0,0),[(.0,.0093),(.024,.00947),(.0328,.018),(.03596,.0723),(.03585,.073),(.0348,.072),(.033,.07137),(.0,.07137)],tea,68,B)
  for j in range(17):
   a=2.09+.064*j+.19*sin(5*j);r=.0342-.0015*cos(1.84*j)
   rad=.00029+.00021*sin(3*j+.2)
   lathe((r*cos(a),r*sin(a),.07151),[(rad,.0),(.8*rad,.00016),(.6*rad,.00019),(0,.0)],tea,7,B)
part('table_silver')
def service(B,full,served=False):
 for sig in (-1,1):
  C=B@T(.264*sig,U(-.016,.018),.771,pi/2*sig+U(-.02,.02))
  box((0,0,.001),(.382,.267,.0019),news,C)
  for d in [-1,1]:
   for j in range(4):box((.163*d,.087+j*.006,.002),(.016+j*.003,.00079,.0007),rattan,C)
  fork(C@T(-.16 if served else -.137,0,.02417 if served else .0001))
  spoon(C@T(.14,.001,-.000085))
  nap=C@T(-.169 if served else 0,.001,.0005)
  fillet(nap,(.006,0,.011),(.053 if served else .069,.241,.019),.008,snow,4)
  fillet(nap,(.011,.002,.021),(.053 if served else .066,.242,.009),.003,dove,4)
  vessel_mug(C@T(.109,.176,.0,U(-.246,.349)),lemon if sig<0 else mint,full)
 # pale wood cutlery sleeve, folded serviettes, spoons and chopsticks
 D=B@T(0,-.354,.771,U(-.095,.094))
 for j in (-1,1):
  box((j*.062,0,.072),(.009,.113,.144),oaklight,D)
  box((0,j*.05,.069),(.127,.009,.136),oaklight,D)
  box((0,j*.05,.134),(.135,.011,.011),zinc,D)
  box((j*.062,0,.134),(.011,.108,.011),zinc,D)
  for k in range(4):box((0,j*(.029+k*.0039),.125-.007*k),(.110,.003,.177-k*.014),linen,D@R(.012*j))
 # Two rows on a raised insert: flared spoons in front, chopstick pairs behind.
 box((0,0,.018),(.114,.09,.036),oaklight,D)
 for j in range(7):
  a=U(-.008,.008)
  x,y,turn=U(-.0006,.0006),U(-.001,.001),U(-.035,.035)
  if j%3==0:
   side=j//3-1
   C=D@T(.034*side+x,-.006+y,.0365,turn)@R(.086*side+a,'Y')
   spoon(C@T(0,0,.103)@R(pi/2))
  else:
   C=D@T((j-3)*.019+x,.005+y,.0365,turn)@R((j-3)*.017+a,'Y')
   for k in [-1,1]:rod((k*.0045,.008,.0),(k*.0056,.008,.218),.0027,steel if j%2 else maple,8,C)
 for sign in [-1,1]:
  x=.033*sign
  lathe((x,.104,0),[(.017,.001),(.024,.008),(.026,.062),(.017,.066)],milk,20,D)
  cyl((x,.104,.069),.022,.013,silver,24,D)
  for j in [-1,0,1]:cyl((x+.006*j,.104,.077),.001,.0025,carbon,7,D)
linen=snow
def venue_tables():
 global htable
 htable=[]
 for j,(y,row) in enumerate([(7.16,[-8.986,-4.843,.187,6.395]),(4.112,[-5.861,-3.066,-.034,3.023,6.273]),(1.604,[-7.03,-4.247,-1.406,1.453,4.276,7.075])]):
  for i,x in enumerate(row):
   a=.1174 if i==1 and not j else U(-.122,.127)
   C=T(x,y+U(-.085,.095),-.146 if j==0 else 0,a)
   if j==0 and i==1:C=T(-5.164,7.345,-.146,.118)
   if j==0 and not i:C=T(-9.973,1.105,-.166,-1.451)
   if j==1:C=T([-5.95,-3.32,-.28,3.39,6.81][i],4.36+hrng.uniform(-.034,.034),0,a)
   if j==2:
    # The remaining covers are beach seats, not another row across the aisle.
    u,v,r=[(-9.68,7.22,.21),(1.49,10.26,-.09),(9.52,7.11,.33),
           (-9.85,4.97,1.52),(9.73,4.38,1.42),(4.84,10.34,-.45)][i]
    C=T(u,v,-.154,r)
   htable.append(C)
 # Secondary seats at the water-side return
 for j in [-1,1]:htable.append(T(9.565,3.39+j*1.762,-.166,pi/2+j*.14) if j<0 else T(11.439,16.888,-.183,.112))
 for i,A in enumerate(htable):
  if 'sample' in args and i!=0:continue
  start(K)
  place(A,A.translation.z<0,-1 if i in (0,1,7,12,15,16) else 1 if i in (3,4,10,13) else 0,i)
  furn=finish('Hawker / Teak table %02d'%(i+1),.00231)
  # Pins are 10.2 mm wide. Their small arc segments must not limit the eased edges of the timber.
  furn.modifiers[0].use_clamp_overlap=False
  start(K)
  service(A,i in (0,1,4,6,9),i==1)
  finish('Hawker / Tableware %02d'%(i+1))
venue_tables()
# Beach sand, including ridges built up at the sea-facing step.
coralsand=measured("Coral fragments • sand","coast_sand_01",(0,.505,.13),(.491,0,.046),'a59073','f2d9bc',.866,.00218)
def drift(x,y):

 z=-.137+values(x,y,.93,15)*.0091+values(x,y,.164,61)*.0072+values(x,y,.036,451)*.0048
 for A in htable[:4]:
  a,b,_=A.translation
  d2=(x-a)**2+(y-b)**2
  z+=.019*np.exp(-d2*1.4)
  for sgn in [-1,1]:
   for u in [-.38,.38,-.946,.936]:
    v=.445 if abs(u)<.5 else .218
    d=np.sqrt((x-a-u)**2+(y-b-sgn*v)**2)
    z+=.026*np.exp(-d*d*185)
 z+=.015*np.maximum(1-abs(y-5.551)*2.1,0)
 return z+1.966
still("37 A pair",K,(-6.731,9.516,1.236),(-4.353,6.936,.494),53,(0,-.052),(3.166,6.3))
still("38 Enamel",K,(-5.191,8.142,1.139),(-4.397,7.192,.697),54,(0,-.035),(1.218,5.6))

# The sand also continues beneath the canopy, held by a white perimeter curb.
remove("09",("Hawker • open pavilion","Hawker • pass","Indirect"))
group("Hawker  /  Roof, counter and staff side")
whitebrick=mat("Glazed zellige • white","dbdcd9",.31,0,"fffef6",(32,42,36),.00064)
burner=mat("Black steel • seasoned","13151a",.34,.636,'5a5a5c',(27,41,44),.00122)
aluminium=mat("Caterer • brushed metal","b6b8c0",.319,.83,"dadcdd",(2.1,11,396),.00021)
slate=mat("Basalt countertop","232528",.209,0,"666870",(88,87,89),.00089)
bench=measured("Counter • trailing oak","wood_table_001",(.956,.7,.002),(.01,.021,.49),"3c2017","824724",.431,.00098,(.096,.841),.16)
glaze=[mat("Indigo tile "+str(i),c,.205) for i,c in enumerate(["173c61","327494","648ea6","304867","243c54"])]
part('hot_station')
part('settling')
part('burners')
stepface=mat('Hawker / slip-resistant stone','959799',.763,0,'bbc0be',(54,23,59),.00063)

def enclosure():
 start(K)
 # step in front of dining court; serving hatch, internal kitchen is tiled
 box((0,-.051,-.117),(17.328,11.201,.205),plaster)
 box((0,-2.801+advance/2,-.009),(17.328,5.601+advance,.014),stone)
 box((0,2.775+advance/2,-.007),(17.274,5.55-advance,.01),coralsand)
 box((0,5.569,-.092),(17.473,.142,.19),stepface)
 for x in np.linspace(-8.624,8.624,15):
  box((x,5.6404,-.096),(.002,.0017,.183),slate)
 box((0,5.587,.002),(17.477,.102,.008),stone)
 for sign in [-1,1]:
  box((sign*8.66,-.034,-.119),(.153,11.365,.241),slab)
  box((sign*8.58,-3.15,1.79),(.144,4.90,3.58),plaster)
  for y in np.arange(-5.5,-.74,.167):box((sign*8.714,y,1.787),(.145,.099,3.574),woodseat)
  box((sign*8.58,.59,3.077),(.239,2.81,.441),plaster)
  box((sign*8.58,-.74,1.72),(.232,.148,3.441),plaster)
 box((0,-5.42,1.746),(17.353,.253,3.489),plaster)
 finish('Hawker / White curbs and side screens',.003)
 start(pass_frame)
 for x,w in [(-6.525,4.018),(2.865,11.295)]:
  box((x,-3.341,1.713),(w,.167,3.42),plaster)
 box((-3.637,-4.204,1.399),(1.738,.068,2.829),aluminium)
 for t in [-1,1]:
  box((-3.637+t*.397,-4.15,1.521),(.753,.067,1.736),steel)
  for j in range(7):box((-3.637+t*.398,-4.108,2.212-.021*j),(.69,.019,.011),slate)
 box((-3.637,-3.346,2.88),(1.6,.157,1.169),plaster)
 for x in [-4.449,-2.824]:box((x,-3.238,1.132),(.078,.153,2.268),steel)
 # white brick above the splashback
 for j in range(19):
  z=1.588+j*.094
  for x in np.arange(-8.422+.094*(j%2),8.454,.188):
   if -4.556<x<-2.745 and z<2.268:continue
   if -2.765<x<-.306:continue
   box((x,-3.247,z),(.185,.022,.091),whitebrick)
 for x in (-8.585,-5.149,-1.709,1.709,5.149,8.585):
  for y in [-.091,5.357-advance]:
   box((x,y,1.723),(.221,.212,3.443),woodside)
   # folded corners, recessed vertical channel
   for dx in (-1,1):
    for dy in (-1,1):box((x+dx*.096,y+dy*.097,1.721),(.052,.077,3.433),bench)
   box((x,y,.052),(.229,.226,.063),bench)
 for y in [-4.936,-.086]:
  box((0,y,3.077),(17.451,.286,.441),plaster)
 finish('Hawker / Split-post colonnade and kitchen wall',.0023)
 start(K)
 box((0,5.346,3.337),(18.339,.17,.187),woodside)
 for x in np.arange(-9.264,9.268,.209):
  box((x,.049,3.492),(.036,12.682,.207),bench)
  box((x,.052,3.393),(.033,12.683,.009),woodseat)
 box((0,0,3.621),(18.635,12.849,.071),walnut)
 for y in (-6.435,6.435):box((0,y,3.633),(18.678,.064,.126),walnut)
 for x in (-9.299,9.299):box((x,0,3.621),(.081,12.819,.191),woodside)
 finish("Hawker / Eaves and rafters",.0023)
 start(K)
 for x in [-6.79,-3.414,.001,3.414,6.79]:
  start(K)
  cyl((x,2.696,3.216),.014,.734,carbon,12)
  lathe((x,2.696,2.836),[(.001,-.072),(.078,-.056),(.089,.004),(.064,.076),(.009,.094)],carbon,36)
  for i in range(3):
   B=T(x,2.696,2.812,tau*i/3+U(.03,.111))
   grid([[B@V((t,v+.04*t,-.116*v)) for v in (-w,0,w)] for t,w in [(.048,.029),(.196,.067),(.629,.079),(.759,.051),(.781,.004)]],walnut)
  fan=finish("Hawker / Slow fans")
  fan.matrix_world=fan.matrix_world@T(0,advance/2,0)
  rotor(fan,x,2.696,103+round(x))
def splash():
 start(pass_frame)
 # Patterns built in the ceramic face. Pattern repeats are shifted across the length.
 for x in np.arange(-8.45,8.491,.1286):
  if -4.538<x<-2.81:continue
  for j in range(5):
   z=1.003+j*.1286
   box((x,-3.241,z),(.1259,.028,.1259),pick(glaze))
   style=pick([1,1,2,3,0])
   if style==1:
    for side in (-1,1):
     for row in (-1,1):
      pts=[(x+side*(.063-.056*sin(a)),-3.223,z+row*(.063-.056*cos(a))) for a in np.linspace(0,pi/2,10)]
      pipe(pts,.0024,whitebrick,n=4)
    box((0,0,0),(.025,.0024,.025),whitebrick,T(x,-3.223,z)@R(pi/4,'Y'))
   elif style==2:
    for i in range(8):
     a=i*pi/4
     box((0,0,0),(.036,.002,.009),mint,T(x+.029*cos(a),-3.223,z-.029*sin(a))@R(a,'Y'))
 # golden carved screen behind cold juice station
 box((-1.546,-3.196,2.201),(2.406,.061,1.43),walnut)
 box((-1.545,-2.841,2.83),(2.491,.721,.334),plaster)
 for x in [-2.752,-.34]:box((x,-2.867,2.126),(.097,.646,1.17),plaster)
 for xx in np.arange(-2.648,-.378,.086):
  for zz in np.arange(1.541,2.695,.093):
   for j in (-1,1):
    p=[(xx+.019*sin(3.14*u)+.041*j*u+.026*sin(15*zz),-3.171,zz+.094*u) for u in np.linspace(0,1,6)]
    pipe(p,.0081,gold,n=5)
    p=[(xx-.019*sin(3.14*u)+.041*j*u+.026*sin(15*zz),-3.17,zz+.094*u) for u in np.linspace(0,1,6)]
    pipe(p,.0072,woodseat,n=5)
 finish("Hawker / Cobalt tile & fretwork")
def foodbar():
 start(pass_frame)
 # separate dry floor access to kitchen, divided into station bays
 for x,w in [(-6.55,3.432),(-1.628,3.915),(4.893,6.862)]:
  box((x,-.286,.564),(w,.817,1.083),umber)
  box((x,-.25,1.124),(w+.186,1.017,.066),slate)
  box((x,-.25,1.076),(w+.11,.968,.021),steel)
  for dx in np.arange(-w/2+.046,w/2,.0907):
   box((x+dx,.151,.562),(.065,.072,1.047),bench)
  for i in [-1,1]:
   for y in np.arange(-.641,.111,.097):box((x+i*w/2,y,.553),(.073,.073,1.042),bench)
 for x in [-6.96,-1.34,1.416,4.151,6.888]:
  box((x,-2.838,.475),(2.735,.721,.934),aluminium)
  for j in [-1,0,1]:
   xx=x+j*.895
   box((xx,-2.463,.494),(.877,.043,.812),aluminium)
   rod((xx-.182,-2.396,.758),(xx+.182,-2.396,.758),.013,carbon)
   for sign in [-1,1]:rod((xx+sign*.173,-2.45,.758),(xx+sign*.173,-2.393,.758),.013,steel)
  box((x,-2.785,.954),(2.761,.891,.053),stone)
 for x in (3.208,7.45,-7.443):
  box((x,-2.834,1.641),(1.298,.748,1.32),aluminium)
  for sign in [-1,1]:
   box((x+sign*.306,-2.447,1.59),(.592,.023,1.127),carbon)
   box((x+sign*.306,-2.423,1.586),(.562,.027,1.063),steel)
   box((x+sign*.306,-2.401,1.561),(.493,.012,.946),aluminium)
   box((x+sign*.306,-2.385,1.561),(.498,.01,.95),window)
   rod((x+sign*.078,-2.327,1.27),(x+sign*.078,-2.327,1.829),.012,silver)
   for z in [1.265,1.823]:rod((x+sign*.078,-2.391,z),(x+sign*.078,-2.327,z),.01,aluminium)
  for z in np.arange(2.187,2.29,.021):box((x,-2.442,z),(1.236,.023,.009),carbon)
 finish("Hawker / Counters • hot, cold & juice",.0037)
 start(pass_frame)
 for x,w in [(4.174,5.686),(-6.534,2.813)]:
  box((x,-1.109,(2.347)),(w,1.643,.412),aluminium)
  box((x,-1.076,2.136),(w-.073,1.597,.053),burner)
  for j in np.arange(-w*.467,w*.473,.0591):box((x+j,-1.096,2.105),(.034,1.29,.035),steel)
  for sign in [-1,1]:
   box((x,-1.083+sign*.673,2.083),(w-.14,.077,.019),cove)
   box((x+sign*(w/2-.033),-1.091,2.081),(.056,1.548,.026),steel)
   for sy in (-1,1):cyl((x+sign*(w/2-.127),-1.096+sy*.699,2.976),.011,.837,steel)
  box((x,-1.341,(3.016)),(w*.559,.836,.861),steel)
 for j in range(4):
  x=4.215+j*.678
  box((x,-1.176,.479),(.665,.868,.901),aluminium)
  box((x,-1.129,.934),(.662,.879,.038),steel)
  for dx in [-.182,.181]:
   cooker_knob(x+dx,.15+j*.26+dx*2.1)
  burner_jets(x,j)
  for row in range(7):box((x,-1.61,.606-row*.037),(.516,.004,.008),carbon)
  for dx in [-.241,.241]:
   cyl((x+dx,-1.481,.176),.034,.347,steel)
  box((x,-1.603,.907),(.656,.016,.009),steel)
  lathe((x,-1.154,.946),[(.216,0),(.256,.02),(.247,.085),(.24,.104),(.212,.104),(.21,.021)],burner,52)
  for k in range(6):
   B=T(x,-1.154,.996,k*tau/6)
   box((.198,0,.039),(.092,.028,.059),carbon,B)
  if j==2:
   lathe((x,-1.158,1.044),[(.12,0),(.181,.019),(.185,.153),(.18,.161),(.17,.159),(.161,.061),(.051,.006)],steel,46)
   for i in [-1,1]:pipe([(x+i*.161,-1.124,1.126),(x+i*.23,-1.127,1.17),(x+i*.23,-1.197,1.17),(x+i*.17,-1.197,1.126)],.009,steel)
   lathe((x,-1.158,1.202),[(.189,0),(.182,.008),(.156,.023),(0,.047)],silver,52)
   cyl((x,-1.158,1.266),.036,.039,carbon)
  else:
   steel_pan(x)
 for j in range(2):
  box((-7.344+j*1.639,-1.146,.487),(1.51,.82,.961),aluminium)
  for k in range(19):
   rod((-7.975+j*1.639+k*.067,-1.532,.976),(-7.975+j*1.639+k*.067,-.766,.976),.014,carbon,10)
 finish("Hawker / Stainless • baffles, burners & wok ring")
enclosure();splash();foodbar()
for x in [-6,0,6]:
 softbox(K,(x,6.854,1.791),(x,.77,1.161),4.171,2.811,205,(.831,.93,1))
 softbox(pass_frame,(x,-2.348,2.746),(x,-1.841,.931),3.241,1.167,117,(1,.963,.886))
softbox(K,(-7.971,2.213,2.061),(-1.396,.315,1.217),3.18,2.213,246,(1,.942,.883))

softbox(pass_frame,(-2.14,-1.331,1.954),(-1.611,-3.068,1.921),1.236,.318,37,(1,.784,.469))
softbox(pass_frame,(4.981,.456,1.941),(5.271,-1.101,1.221),1.241,.457,69,(1,.966,.914))
softbox(K,(-5.384,5.807,3.124),(-4.921,7.042,.683),5.104,2.964,198,(1,.937,.841))
group("Hawker  /  Mise en place")
food_rng=random.Random(174382)
sauces=[mat("Bottles • "+tag,col,.172) for tag,col in [("palm","472115"),("fermented","210f09"),("chilli","871c0b"),("green","283927")]]
dryspices=[mat("Produce • "+tag,col,.564,0,col2,(62,75,50),.00096) for tag,col,col2 in [("lime","5d7f15","b7b340"),("mango","dd7e06","ffb416"),("chili","ab1f0e","db2e11"),("leaves","22692c","729844"),("ginger","b48744","f2df9f")]]
celadon=mat("Spun celadon","98b1ae",.246,0,"d0d7c9",(21,24,34),.00053)
part('greengrocer')
def bottle(C,j):
 s=food_rng.uniform(.85,1.115)
 C=C@Matrix.Scale(s,4)
 lathe((0,0,0),[(0,.004),(.034,.003),(.038,.009),(.038,.147),(.032,.161),(.014,.187),(.012,.25),(.009,.251)],sauces[j%4],22,C)
 cyl((0,0,.096),.0384,.086,pick([mint,news,lemon,linen]),22,C)
 cyl((0,0,.252),.015,.022,[dryspices[2],gold,carbon][j%3],18,C)
 for z in [.058,.112,.132]:cyl((0,0,z),.0387,.0038,pick([gold,sauces[2],sauces[1]]),20,C)
 for k in range(4):cyl((0,0,.071+.008*k),.0389,.0013,sauces[0],20,C)
def dishes(C,n,r,m):
 for i in range(n):
  # The foot ring seats on the flat well below; limit play at the sloping rim.
  x=U(-.00035,.00035);y=U(-.00035,.00035)
  lathe((x,y,.0168*i),[(0,.003),(.49*r,0),(.53*r,0),(.62*r,.008),(.91*r,.027),(r,.045),(.98*r,.052),(.91*r,.041),(.59*r,.01665),(0,.01665)],m,36,C)
  lathe((x,y,.0168*i),[(r,.0435),(.995*r,.046)],ebony,36,C)
def pantry():
 start(pass_frame)
 for x,j,w in [(-8,1,.449),(-7.358,0,.528),(-6.752,1,.492),(-6.203,3,.448),(2.572,1,.483),(4.684,2,.465),(5.57,0,.426),(-2.751,1,.412),(-2.241,0,.424)]:
  crate(T(x,-.118,1.158,U(-.051,.064)),w,.348,.0455,j)
 for i,x in enumerate((-5.64,-1.293,-.762,3.115,6.635)):
  B=T(x,-.27,1.157,.032)
  box((0,0,.101),(.452,.29,.024),oaklight,B)
  for k in [-1,1]:box((.204*k,0,.051),(.024,.29,.101),woodseat,B)
  for j in range(5):bottle(B@T((j-2)*.09,.054,.116),j+i)
 for x,z in [(-3.274,1.157),(-.327,1.157),(.063,1.157),(3.623,1.157),(2.093,1.157),(7.416,1.157),(7.883,1.157)]:
  dishes(T(x,-.082,z),food_rng.randint(3,9),U(.121,.17),pick([mint,milk,celadon]))
  dishes(T(x,-.408,z),food_rng.randint(6,12),.123,celadon)
 for x in [-2.881,4.015,5.92]:
  for j in range(3):
   xx=x+.105*j
   for k in range(3):
    cyl((xx,.137,1.196+k*.078),.046,.076,lemon,24)
    for z in [-.031,.031]:cyl((xx,.137,1.196+k*.078+z),.048,.007,gold,24)
   cyl((xx,.137,1.397),.017,.017,steel)
   rod((xx,.193,1.16),(xx,.193,1.403),.004,steel)
   rod((xx,.193,1.403),(xx,.137,1.403),.004,steel)
 for j in range(12):
  C=T(-2.512+j*.189,-2.559,.988)
  lathe((0,0,0),[(0,.001),(.079,.006),(.079,.262),(.058,.287),(.056,.303),(.036,.31)],window,22,C)
  cyl((0,0,.291),.063,.019,steel,26,C)
  cyl((0,0,.095),.071,.178,pick(dryspices),24,C)
  cyl((0,0,.112),.073,.066,news,22,C)
 assembly=finish("Hawker / Produce • preserves and lacquer trays")
 assembly["Produce starts"]=[k[0] for k in produce_starts]
 assembly["Produce ends"]=[k[1] for k in produce_starts]
 assembly["Crate bases"]=[k[2] for k in produce_starts]
 start(pass_frame)
 for j in range(6):
  x=3.413+j*.52
  if j in (1,3,5):
   C=T(x,-.538,1.157)
   lathe((0,0,0),[(0,.001),(.057,0),(.063,.0002),(.065,.003),(.066,.008),(.066,.179),(.067,.181),(.067,.184),(.065,.186),(.062,.186),(.060,.18),(.059,.036),(.056,.010),(0,.010)],aluminium,24,C)
   for n in range(8):
    # Start at the bottom, not the mouth. Keep one sector per spoon.
    angle=n*tau/8+j*.51+U(-.063,.063)
    B=C@T(0,0,0,angle)@T(U(.020,.022),0,.0112)@R(U(.137,.175),'Y')@R(U(-.38,.38),'Z')
    lathe((0,0,0),[(0,0),(.0054,.0001),(.0057,.004),(.0047,.109),(.004,.222),(.0048,.287),(0,.288)],silver,16,B,.62)
    rows=[]
    for ratio,depth in [(0,-.003),(.42,-.001),(.79,.0028),(.972,.008),(1,.0095),(.968,.0106),(.85,.0055),(.58,.00175),(.29,-.00084),(0,-.0016)]:
     rows.append([B@V((.0191*ratio*sin(a),depth-.006,.306+.0265*ratio*cos(a)))for a in np.arange(27)*tau/27])
    grid(rows,silver,True,True)
  else:
   for k in (0,1):
    C=T(x+.175*k,-.621,1.157)
    lathe((0,0,0),[(0,0),(.071,.001),(.072,.083),(.076,.089),(.071,.096),(.065,.086),(.064,.016)],steel,27,C)
    cyl((0,0,.073),.063,.018,pick(dryspices),21,C)
    rod((0,0,.08),(.012,-.082,.184),.004,silver,10,C)
 # The island seed is shared across downstream modules.
 for _ in range(64):
  for j in range(5):rng.random()
  pick(dryspices[2:])
 finish("Hawker / Wok • mise en place")
 wok_food()
 softbox(pass_frame,(5.11,-1.116,1.996),(4.95,-1.17,1.08),1.44,.49,31,(1.,.879,.715))
 # 34 at tables and six counter stools
 start(pass_frame)
 for x in [-7.684,-6.429,-5.102,4.553,6.351,7.726]:
  C=T(x,.611,0,U(-.08,.08))
  for k in (-1,1):
   for j in (-1,1):beam((k*.196,j*.166,.0),(k*.154,j*.141,.798),.033,.035,woodseat,C)
   beam((.184*k,-.163,.239),(.184*k,.163,.239),.023,.023,woodside,C)
   rod((-.177,k*.169,.256),(.177,k*.169,.256),.011,steel,10,C)
  box((0,0,.806),(.428,.366,.047),woodside,C)
 finish("Hawker / Counter stools",.003)
pantry()
still("39 Kitchen",pass_frame,(6.637,-2.247,1.557),(4.638,-.855,1.21),39.5,(0,.014),(2.34,6.3))
