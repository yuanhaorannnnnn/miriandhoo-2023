"""Vanity, tub, shower bay, beverage station and ambient light details.
Reference features from winter 2023–2024. Objects are individual assemblies."""
remove('02',("146 • rainfall",))
group("146  /  Bath • stone and chrome")
marble=measured("Marble • floating vanity","white_marble",(0,.567,.042),(.542,.064,1.12),"655f59","eeeae2",.29)
marbleA=measured("Calacatta • bookmatched A","white_marble",(0,.01,.422),(.713,.05,0),"534f4e","fcf9f1",.25)
marbleB=measured("Calacatta • bookmatched B","white_marble",(0,.01,.422),(-.713,-.05,0),"534f4e","fcf9f1",.25)
marbleB.node_tree.nodes.get('Vector Math.002').inputs[1].default_value=(.713*2*4.924+.135,0,0)
if (base/'assets'/'white_marble_diff.jpg').exists():
 for ma in [marbleA,marbleB]:
  tex=next(n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE')
  tex.extension='REPEAT'
dayglass=glassmat("Shower • edge","ced6dd",.072,1.504,(.963,.986,.984))
privacy=mat('Frosted • etched','bececa',.489)
bs.inputs['Transmission Weight'].default_value=.69
pewter=mat("Brushed pewter","84847f",.449,.513)
basalt=mat('Basalt • tray','4a4540',.337,0,'757467',(142,136,93),.00014)
shower=mat('Bath mat • woven','846b59',.756,0,'c0ac94',(7,232,103),.00099)
paper=mat('Tissue • silk','fbfff9',.662)
brume=mat('Bottle • mineral','d1e9e4',.099)
bs.inputs['Transmission Weight'].default_value=.94
bs.inputs['IOR'].default_value=1.395
lin=mat("Warm cove","ffcd88",.408,0,emit=8.76)
seasalt=oldmat("Terry cotton")
def flacon(B,size=.997):
 B=B@Matrix.Scale(size,4)
 lathe((0,0,0),[(0,.003),(.025,.0),(.032,.092),(.031,.147),(.016,.217),(.012,.24),(.014,.246),(.012,.249),(.009,.236),(.013,.219),(.027,.131),(.029,.016),(0,.009)],brume,34,B)
 cyl((0,0,.249),.014,.021,zinc,29,B)
 for z in [.088,.093,.099]:cyl((0,0,z),.0324,.001,plaster,30,B)
def tap(B):
 cyl((0,0,.003),.031,.006,silver,32,B)
 cyl((0,0,.124),.018,.248,silver,32,B)
 cyl((0,0,.228),.023,.079,silver,32,B)
 box((-.102,0,.247),(.236,.041,.028),silver,B)
 cyl((-.204,0,.229),.014,.013,carbon,26,B)
 rod((0,0,.225),(0,.064,.225),.018,silver,21,B)
 rod((-.051,.065,.235),(0,.065,.237),.005,silver,13,B)
def layered_towels(B,n,w=.288,d=.187):
 for i in range(n):
  C=B@T(U(-.004,.004),U(-.004,.004),.0227+i*.045,U(-.028,.028))
  fillet(C,(0,0,0),(w,d,.0458),.0159,seasalt)
  for k in range(6):
   z=-.0114+.004*k
   box((0,-d/2-.0004,z),(w-.009,.002,.002),dove,C)
  for t in [-.369,.369]:box((w*t,0,.0227),(.014,d-.025,.0014),dove,C)
def sink(B):
 # rolled rectangular porcelain, with basin cavity. All profiles are true sections.
 rows=[]
 for w,d,r,z in [(.291,.556,.092,.001),(.392,.691,.104,.018),(.421,.719,.123,.069),(.43,.725,.128,.107),(.424,.719,.124,.118),(.403,.691,.112,.121),(.377,.673,.104,.104),(.327,.614,.09,.072),(.266,.437,.084,.036),(.129,.226,.045,.026),(.067,.071,.032,.021)]:
  rows.append([B@V(v) for v in perimeter(w,d,r,z,15)])
 grid(rows,milk,True,True)
 cyl((0,0,.026),.035,.013,zinc,44,B)
def bath():
 start(H)
 # Gallery floor with individual limestone flags
 for j in range(8):
  for k in range(10):box((4.431+j*.451,1.709+k*.551,-.032),(.449,.549,.067),stone)
 box((4.189,4.187,.002),(.024,5.438,.003),zinc)
 # Floor & wall detailing, bath enclosure
 for i in range(4):
  x=4.349+i*.955
  box((x,1.471,1.386),(.953,.073,2.79),marbleA if i%2==0 else marbleB)
  box((x,2.098,.007),(.953,1.193,.009),marble)
 box((7.832,4.358,1.561),(.077,5.342,3.15),plaster)
 box((3.964,2.021,1.432),(.089,1.397,2.865),plaster)
 box((5.92,4.178,3.233),(4.09,5.457,.101),plaster)
 box((5.914,2.016,2.751),(3.839,1.374,.083),plaster)
 for x in [3.997,7.681]:
  box((x,4.168,2.793),(.125,5.44,.171),carbon)
  box((x,4.16,2.901),(.063,5.425,.031),lin)
 for y in [2.769,6.596]:
  box((5.878,y,2.796),(3.822,.127,.177),carbon)
  box((5.88,y,2.887),(3.686,.075,.016),lin)
 box((5.918,1.716,2.709),(3.579,.028,.018),lin)
 # vanity • clear shadow gap, glass shelf and cabinets
 box((7.413,4.93,.786),(.737,3.104,.139),marble)
 box((7.118,4.931,.735),(.153,3.105,.125),marble)
 box((7.743,4.931,1.149),(.099,3.161,.637),plaster)
 box((7.732,4.927,1.813),(.108,3.214,1.129),ebony)
 box((7.666,4.926,1.821),(.026,2.934,.886),mirror)
 box((7.569,4.935,.158),(.454,3.01,.051),walnut)
 box((7.569,4.935,.354),(.468,3.01,.038),walnut)
 for y in (3.456,4.916,6.404):box((7.547,y,.251),(.457,.025,.193),walnut)
 for x in [7.475,7.706]:box((x,4.95,.129),(.029,2.827,.01),lin)
 for y in [3.391,6.463]:
  box((7.626,y,1.791),(.134,.126,.461),carbon)
  box((7.554,y,1.791),(.029,.077,.389),cove)
  for sign in [-1,1]:box((7.628,y+.064*sign,1.791),(.093,.009,.402),cove)
 finish("146 / Vanity • bookmatch and rear cove",.003)
 start(H)
 # bowl silhouettes, separate traps, shutoffs and corner valves
 for y in [4.115,5.733]:
  sink(T(7.318,y,.857))
  tap(T(7.601,y,.858))
  pipe(spline([(7.36,y,.749),(7.36,y,.573),(7.4,y,.512),(7.456,y,.521),(7.491,y,.581),(7.792,y,.594)]),.019,steel)
  for k in [-1,1]:
   rod((7.746,y+k*.129,.556),(7.658,y+k*.129,.556),.032,steel)
   cyl((7.655,y+k*.129,.553),.027,.079,steel)
 layered_towels(T(7.355,3.593,.858),2)
 layered_towels(T(7.355,6.269,.858),2)
 for sign in [-1,1]:
  flacon(T(7.611,4.932+sign*.19,.85551),1.06)
  cyl((7.498,4.937+sign*.184,.901),.039,.091,milk)
  cyl((7.498,4.937+sign*.184,.947),.037,.006,dove)
  # rolled towels
  B=T(7.414,4.918+sign*.082,.4522,sign*.021)@R(pi/2,'Y')
  cyl((0,0,0),.079,.311,seasalt,48,B)
  pipe([(.0022*t*cos(t),.0022*t*sin(t),-.156) for t in np.linspace(0,35.8,208)],.0027,dove,B,n=6)
 fillet(I,(7.524,4.927,.916),(.118,.24,.117),.008,basalt)
 fillet(I,(7.524,4.927,.972),(.043,.119,.008),.003,umber)
 for j in range(5):
  grid([[(7.524+.013*sin(3*i+j+.31*k)*k,4.927+.031*(i-2),.964+.029*k+.006*sin(i*2.936+j)) for i in range(5)] for k in range(3)],paper)
 fillet(I,(7.27,4.917,.871),(.224,.394,.022),.007,basalt)
 for j in range(4):
  fillet(I,(7.267,4.786+.086*j,.889),(.16,.077,.017),.004,dove)
  box((7.265,4.786+.086*j,.898),(.002,.045,.001),gold)
 finish("146 / Vanity • porcelain, linen, bottled water")
 # Sanitary fittings
 start(H)
 for x1,x2 in [(3.931,4.607),(4.61,5.449),(5.469,6.32),(6.324,7.155),(7.161,7.81)]:
  grid([[(x,2.778,z) for x in (x1,x2)] for z in (.015,2.692)],dayglass)
  for x in [x1,x2]:box((x,2.779,1.361),(.007,.011,2.674),steel)
  if x1 in [4.61,6.324]:
   for z in [.236,2.413]:box((x1,2.781,z),(.132,.051,.092),silver)
   y2=2.853;xm=(x1+x2)*.5
   pipe([(xm-.216,2.797,1.047),(xm-.219,y2,1.047),(xm+.218,y2,1.047),(xm+.218,2.797,1.047)],.012,silver)
   grid([[(xm+u,y,z+.004*cos(u*85.)) for u in np.linspace(-.128,.128,41)] for y,z in [(y2-.018,.812),(y2-.021,1.048),(y2,1.066),(y2+.023,1.058),(y2+.025,.698)]],towel)
 grid([[(5.459,y,z) for y in (1.501,2.762)] for z in (.017,2.681)],privacy)
 grid([[(x,2.784,z) for x in (3.961,4.598)] for z in (.307,2.16)],privacy)
 box((4.662,1.515,1.024),(.256,.027,.129),steel)
 lathe((4.668,1.824,.16),[(.117,0),(.159,.032),(.199,.183),(.19,.241),(.165,.244),(.142,.121),(.003,.114)],milk,54,sy=1.409)
 fillet(I,(4.668,1.829,.419),(.391,.552,.045),.021,milk)
 box((4.668,1.615,.314),(.368,.266,.227),milk)
 box((5.295,2.113,.213),(.244,.283,.419),ebony)
 cyl((6.524,2.091,2.613),.016,.198,silver)
 cyl((6.524,2.091,2.512),.179,.026,silver,48)
 for i in range(56):
  t=i*2.4;r=.148*sqrt(i/56)
  cyl((6.524+r*cos(t),2.091+r*sin(t),2.498),.003,.003,carbon,7)
 rod((7.682,1.991,.815),(7.682,1.991,2.014),.009,silver)
 rod((7.684,2.056,1.669),(7.686,2.056,1.903),.016,silver)
 cyl((7.686,2.064,1.914),.043,.036,silver)
 pipe(spline([(7.683,2.046,1.685),(7.69,2.063,.473),(7.704,1.872,.247),(7.711,1.664,.341),(7.701,1.725,1.246)],10),.0086,silver)
 rod((7.78,2.177,1.147),(7.681,2.177,1.147),.057,silver)
 box((6.489,2.136,.016),(.231,.083,.009),steel)
 for i in range(17):box((6.389+.0125*i,2.136,.021),(.006,.059,.001),carbon)
 finish("146 / Rainfall, hand shower, WC & screen")
 start(H)
 # Oval tub: near-flat straight sides, flare, rim, overflow, drain and filler
 cyl((5.06,4.821,.00775),.272,.0125,pewter,80,sy=2.148)
 lathe((5.06,4.821,.008),[(0,.006),(.287,.006),(.324,.042),(.372,.135),(.409,.244),(.431,.341),(.448,.536),(.449,.576),(.447,.598),(.439,.609),(.424,.609),(.412,.598),(.393,.383),(.346,.207),(.283,.124),(.222,.108),(0,.108)],milk,112,sy=2.148)
 cyl((5.06,4.813,.121),.044,.006,steel,32)
 box((5.463,4.821,.553),(.012,.099,.018),silver)
 cyl((5.632,4.443,.0185),.062,.034,silver,32)
 pipe(spline([(5.632,4.443,.024),(5.632,4.443,.644),(5.611,4.443,.789),(5.526,4.443,.876),(5.41,4.443,.895),(5.31,4.443,.841),(5.274,4.443,.769)],8),.0183,silver,I,19)
 rod((5.632,4.452,.721),(5.63,4.535,.721),.029,silver)
 rod((5.63,4.532,.729),(5.63,4.537,.818),.006,silver)
 box((6.008,4.797,.011),(.578,1.631,.019),shower)
 for y in (4.012,5.575):
  for k in [-.006,.006]:box((6.008,y+k,.0215),(.568,.006,.002),snow)
 # Parallel to the doors, clear of the hem even with the bath curtain drawn.
 for x in (4.878,5.47):
  lathe((x,6.29,.0015),[(0,0),(.044,0),(.046,.002),(.046,.015),(.043,.018),(.021,.021),(.018,.026),(.018,.037),(.014,.037)],silver,40)
  cyl((x,6.29,.315),.014,.57,silver,32)
 bends=[(x-.05*cos(a),6.29,.6+.05*sin(a)) for x,t in [(4.928,0),(5.42,pi/2)] for a in np.linspace(t,t+pi/2,15)]
 pipe(bends,.014,silver,n=24)
 finish('146 / Freestanding bath • mixer and robe rail')
 for y in [3.366,6.496]:
  lamp((7.346,y,1.797),8,.17,H,(1,.792,.567))
 softbox(H,(7.278,4.943,2.97),(7.743,4.96,2.857),2.717,.185,77,(1,.757,.472))
 softbox(H,(7.447,4.883,.133),(7.33,4.904,0),1.913,.125,8.3,(1,.748,.481))
 softbox(H,(5.614,1.956,2.509),(5.738,1.551,1.852),2.81,.23,38,(1,.847,.681))
 softbox(H,(5.953,4.993,2.969),(5.763,4.483,.188),1.69,1.437,59,(1,.944,.84))
bath()
still('40 The other side',H,(-.913,3.398,1.218),(4.593,4.61,1.086),22,(0,-.045))
still('41 Lagoon daybed',H,(-7.286,5.975,1.396),(-4.679,1.736,1.118),23,(0,-.072))
still('42 White stone',H,(4.458,6.053,1.527),(7.437,4.042,1.231),21,(0,-.02))
still('43 Bath horizon',H,(5.059,4.691,1.17),(5.129,9.469,1.026),20,(0,-.077))
still('44 Behind the glass',H,(5.523,4.631,1.41),(5.744,1.224,1.412),18)
