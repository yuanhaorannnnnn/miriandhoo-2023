"""146 / joinery by structural bay. +Y is the sunrise side."""
def slats(B,p,width,bottom,top,spacing=.059,w=.032,depth=.046,back=umber):
 x,y=p
 box((x,y-.012,(bottom+top)/2),(width,.023,top-bottom),back,B)
 n=round(width/spacing)
 for i in range(n):
  box((x-width/2+(i+.5)*width/n,y+depth/2,(bottom+top)/2),(w,depth,top-bottom),oak if i%4 else oaklight,B)
def ceiling():
 start(H)
 # Edge of slatted cavity and standing beams facing the glazing. Tube flange relief.
 box((0,4.16,3.866),(15.98,5.67,.136),umber)
 for j in range(41):
  y=1.435+.134*j
  box((0,y,3.771),(15.935,.131,.048),maple)
 for x in np.arange(-7.862,7.95,.758):
  box((x,4.155,3.662),(.124,5.642,.213),carbon)
  for z in (3.567,3.734):box((x,4.155,z),(.135,5.651,.021),carbon)
 for x in (-7.86,-4.262,-.608,3.839,7.768):
  box((x,4.189,2.958),(.142,5.588,.204),carbon)
  box((x,4.189,2.853),(.171,5.59,.015),carbon)
  box((x+.04,4.162,2.842),(.023,5.44,.009),zinc)
 for y in (1.516,6.719):
  box((0,y,2.974),(15.777,.247,.234),carbon)
  box((0,y,2.859),(15.791,.266,.026),carbon)
 for x,orientation in [(-7.856,-pi/2),(-4.268,-pi/2),(-4.268,pi/2),(-.604,pi/2),(-.604,-pi/2),(3.836,pi/2),(3.836,-pi/2),(7.772,pi/2)]:
  slats(T(x,4.169,0,orientation),(0,0),5.265,3.037,3.763,.059,.037,.029)
 for y,t in ((1.508,0),(6.723,pi)):
  slats(T(0,y,0,t),(0,0),15.674,3.023,3.769,.057,.035,.026)
 # slat field over the head partition
 slats(T(),(1.6,2.785),3.58,2.924,3.78,.056,.036,.034)
 # suspended rail over the bed
 for j in (-1,1):
  box((1.666+j*1.081,4.406,2.756),(.039,2.452,.054),zinc)
  box((1.666,4.406+j*1.209,2.756),(2.188,.039,.054),zinc)
  for k in (-1,1):rod((1.666+j*1.084,4.406+k*1.213,2.772),(1.666+j*1.084,4.406+k*1.213,3.803),.0043,carbon,8)
 finish('146 / Ventilated soffit • beams and track',.003)
 start(H)
 for i,(x,y) in enumerate([(1.646,4.389),(-5.98,4.319)]):
  start(H)
  cyl((x,y,3.467),.015,.592,carbon,16)
  lathe((x,y,3.184),[(0,-.077),(.082,-.071),(.106,-.058),(.109,-.019),(.073,.053),(.03,.091),(.0,.091)],carbon,48)
  for j in range(3):
   B=T(x,y,3.144,j*tau/3+.212+i*.092)
   grid([[B@V((t+.081,v*t**.37+t*.064,.012*sin(t*1.8)+v*(.186*t-.324))) for v in [-w,0,w]] for t,w in [(.01,.073),(.166,.113),(.471,.117),(.671,.113),(.711,.083),(.744,.041),(.756,.003)]],maple)
  rotor(finish('146 / Fans • curved wooden blades'),x,y,91+i*7)
def bedroom_floor():
 start(H)
 # 9 cm strips, varying length. Solid sill under every edge and a central cut-out over the water.
 for j in range(62):
  y=1.42+(j+.5)*.09
  for a,b in ([(-7.94,-6.93),(-5.26,4.203)] if 3.39<y<5.021 else [(-7.94,4.203)]):
   while a<b-.002:
    e=min(b,a+U(.702,1.53));box(((a+e)/2,y,-.042),(e-a-.00056,.08948,.084),pick(floorboards));a=e
 for a,b in [(-7.97,-6.884),(-5.319,4.178)]:box(((a+b)*.5,4.137,-.126),(b-a,5.62,.074),umber)
 for y in [2.39,5.978]:box((-6.091,y,-.128),(1.69,2.015,.07),umber)
 finish('146 / Quarter-sawn floor',.0007)
 start(H)
 for x in [-6.906,-5.292]:
  box((x,4.201,-.107),(.089,1.727,.215),carbon)
  box((x,4.201,.007),(.012,1.696,.009),zinc)
 for y in [3.391,5.013]:
  box((-6.1,y,-.107),(1.63,.085,.215),carbon)
  box((-6.1,y,.006),(1.629,.012,.011),zinc)
 for x in [-6.856,-5.34]:
  for y in [3.46,4.218,4.956]:cyl((x,y,-.01),.011,.024,steel,12)
 grid([[(x,y,.002) for x in (-6.879,-5.314)] for y in (3.404,5.003)],window)
 finish('146 / Observation glass • stainless surround',.0018)
def partition():
 start(H)
 box((1.6,2.752,1.484),(3.57,.112,2.971),oak)
 box((1.6,2.828,.613),(3.57,.076,1.22),oaklight)
 slats(I,(1.6,2.819),3.562,1.205,3.019,.0513,.029,.051,oak)
 for x in (-.19,3.396):box((x,2.766,1.57),(.045,.119,3.145),oak)
 box((1.601,2.871,2.913),(3.636,.055,.041),maple)
 # Open bench at the bath end of the closet and paired mirrors
 for x in [-.026,.493,1.012]:
  box((x,1.765,1.45),(.518,.614,2.88),walnut)
  box((x,2.084,1.454),(.512,.03,2.863),oak)
  rod((x+.19,2.127,.893),(x+.19,2.127,1.218),.008,zinc)
 for x in [1.557,2.106,2.655,3.204]:
  box((x,1.615,1.464),(.547,.222,2.891),ebony)
  box((x,1.742,1.474),(.543,.024,2.859),walnut)
 box((2.355,1.851,.414),(2.129,.689,.089),walnut)
 box((2.355,1.988,2.712),(2.13,1.321,.087),ebony)
 for j in range(5):box((2.346,1.742+.087*j,.454),(2.033,.081,.019),maple)
 for x in [1.354,3.367]:
  box((x,1.877,.223),(.059,.583,.44),walnut)
  box((x,1.855,.08),(.071,.598,.156),ebony)
 for x in [-3.775,-1.782]:
  box((x,2.169,1.509),(.693,1.339,3.03),oak)
  if x<-2.:
   box((x,2.862,.443),(.684,.331,.833),walnut)
   box((x,2.866,.876),(.72,.358,.046),stone)
  box((x,2.849,1.897),(.681,.051,2.103),oak)
 for x in [-3.401,-2.157]:
  box((x,2.026,1.334),(.039,1.224,2.63),ebony)
  box((x,2.631,1.186),(.012,.03,.218),steel)
 box((-2.782,2.007,2.657),(1.244,1.22,.123),maple)
 for x in [-.9,-4.149]:
  box((x,2.834,1.553),(.918,.057,2.913),oak)
  box((x+.388,2.87,1.13),(.027,.014,.143),zinc)
 box((-5.788,1.472,1.51),(4.32,.111,2.984),plaster)
 box((-5.753,1.54,.082),(4.344,.033,.164),walnut)
 finish('146 / Fluted partition • return and closet',.0024)
 start(H)
 for x in [2.603,.307]:
  B=T(x,1.944 if x>1 else 2.127,1.567,-.053 if x>1 else 0)@R(-pi/2)
  cyl((0,0,0),.268,.038,walnut,72,B)
  cyl((0,0,.023),.261,.012,mirror,72,B)
 for x in (-3.144,2.992,1.416,6.479):
  cyl((x,2.019,2.642 if x<0 else 2.75),.059,.013,emit,26)
 box((2.333,1.828,1.476),(2.126,.139,2.376),walnut)
 for x in (1.509,2.131,2.857,3.355):box((x,1.899,1.48),(.004,.006,2.342),ebony)
 for x in (1.682,2.974):cyl((x,2.344,2.665),.046,.009,emit)
 finish("146 / Porthole mirrors")
 softbox(H,(2.611,2.347,2.632),(2.188,1.883,1.157),1.153,.153,51.67,(1,.813,.615))
 softbox(H,(-2.634,2.011,2.516),(-2.706,1.904,.201),.856,.43,13.5,(1,.737,.528))
def curtain(x,w,seed,bath_end=False):
 # Keep both layers inside the pelmet, including the wind envelope at the hem.
 yp,pitch,top=(6.628,.088,2.676) if bath_end else (6.53,.148,2.778)
 A=U(0,2*pi);amp=U(.024,.03) if bath_end else U(.037,.046)
 for n,m in enumerate((drape,drape2)):
  rows=[]
  for v in np.linspace(0,1,37):
   row=[]
   for u in np.linspace(0,1,119):
    fold=6.24*u+.101*sin(8.2*u+A)+.035*sin(2.6*v+u*4)-.081*u*v
    g=cos(tau*fold)
    dx=(u-.5)*w*(1+.22*(1-v)**2)+.011*sin(4*v+seed)*u
    y=yp+pitch*n+amp*g+.006*cos(5*fold+v)+(.009 if bath_end else .027)*sin(u*3+2.38*v)
    z=.032+(top-.032)*v+.009*sin(tau*fold+1.69)*(1-v)+.004*cos(u*11)+.003*sin(v*tau*1.25)
    row.append((x+dx,y,z))
   rows.append(row)
  grid(rows,m)
  for k in [0,-1]:pipe([row[k] for row in rows],.002,m,n=6)
  pipe(rows[1],.0019,sofa,n=6)
  for px,py,pz in rows[-1][5::10]:
   rod((px,py,pz-.002),(px,yp+pitch*n,top+.024),.0025,zinc,8)
def glassworks():
 start(H)
 for x1,x2 in [(-7.905,-4.324),(-.543,3.756),(3.982,7.821)]:
  w=(x2-x1)/3
  for j in range(3):
   x=x1+w/2+j*(w if x1<-6 else .045);y=6.993-j*.062
   if -.8<x1<0:x-=.509
   for p in [-1,1]:
    box((x+p*(w-.056)/2,y,1.423),(.056,.056,2.803),oak)
    box((x+p*(w-.067)/2,y-.028,1.423),(.011,.009,2.739),carbon)
    box((x,y,.024 if p<0 else 2.776),(w,.054,.052),maple)
   if j==2:
    box((x+w/2-.032,y-.041,1.119),(.031,.021,.181),zinc)
    box((x+w/2-.032,y-.054,1.119),(.019,.009,.149),carbon)
   grid([[(u,y,z) for u in (x-w/2+.043,x+w/2-.043)] for z in (.027,2.792)],window)
   box(((x2+x1)/2,y,.007),(x2-x1,.018,.013),steel)
  box(((x1+x2)/2,6.937,2.824),(x2-x1,.301,.096),ebony)
 # Central picture window with deep sill, flush laminated panes and full timber reveals.
 box((-2.403,6.895,.173),(3.654,.823,.352),oak)
 box((-2.403,6.871,.371),(3.711,.839,.064),walnut)
 for x in [-4.202,-.604]:
  box((x,6.928,1.581),(.112,.707,2.711),oak)
 for x in np.arange(-4.132,-.732,1.139):
  grid([[(u,7.174,z) for u in (x,x+1.139)] for z in (.398,2.876)],window)
  box((x,7.175,1.626),(.009,.017,2.446),steel)
 box((-2.387,6.957,2.786),(3.617,.697,.155),ebony)
 box((-6.017,6.953,3.36),(3.822,.298,1.001),oak)
 # End wall extra glazing retained per the marked villa.
 for y1,y2 in [(1.42,3.411),(3.411,5.311),(5.311,6.889)]:
  grid([[(-7.971,y,z) for y in (y1,y2)] for z in (.008,2.867)],window)
  box((-7.953,y1,1.499),(.089,.044,2.99),oak)
 for x in [-7.933,-4.232,-.6,3.844,7.874]:
  box((x,6.966,1.48),(.187,.193,2.969),oaklight)
  box((x,6.938,.043),(.198,.204,.086),ebony)
 finish('146 / Lift-slide panels • tracks • ocean bay',.0021)
 start(H)
 for left,right in [(-7.9,-4.31),(-.54,3.76)]:
  for y in (6.53,6.678):box(((left+right)/2,y,2.823),(right-left,.027,.047),ebony)
  for x in np.linspace(left+.1,right-.1,6):box((x,6.596,2.837),(.026,.186,.019),ebony)
 for y in (6.628,6.716):box((5.878,y,2.703),(3.822,.024,.014),ebony)
 for x in np.linspace(4.1,7.67,6):box((x,6.67,2.714),(.022,.139,.014),ebony)
 finish('146 / Sheer runners',.0015)
 start(H)
 # Stack beside the deep picture-window returns, not across their sill.
 for j,(x,w) in enumerate([(-7.635,.396),(-4.614,.435),(-.134,.55),(3.39,.567),(7.382,.405)]):
  curtain(x,w,j,j==4)
 finish('146 / Twin-track sheers')
def console():
 start(H)
 # Grounded console. TV has a smoked glossy panel, no silver backing.
 box((-7.677,4.055,.306),(.415,4.626,.612),walnut)
 for y in (2.614,3.609,4.604,5.599):
  box((-7.439,y,.362),(.061,.971,.423),ebony)
 box((-7.646,4.06,.639),(.49,4.64,.054),ebony)
 box((-7.84,3.934,1.702),(.111,2.744,2.072),plaster)
 box((-7.84,3.934,2.777),(.111,2.744,.078),ebony)
 box((-7.596,4.024,1.063),(.07,1.241,.722),carbon)
 box((-7.553,4.024,1.068),(.016,1.217,.69),shade)
 box((-7.596,4.024,.692),(.049,.21,.02),carbon)
 box((-7.57,4.016,.674),(.26,.567,.016),steel)
 # Back cleat bears on the console; end trestles leave a full knee bay facing +X.
 box((-7.294,5.89,.741),(1.224,.98,.05),walnut)
 box((-7.644,5.89,.691),(.428,.876,.05),ebony)
 for y in (5.465,6.315):
  box((-7.064,y,.693),(.674,.049,.046),ebony)
  for x in (-7.329,-6.777):
   box((x,y,.342),(.054,.049,.656),ebony)
   box((x,y,.007),(.051,.046,.014),zinc)
  box((-7.053,y,.16),(.52,.031,.039),ebony)
 finish('146 / Television and writing desk',.004)
 lamp((-7.127,4.61,2.554),97,1.02,H,(1,.921,.793))
group("146  /  Timber and ocean glass")
ceiling();bedroom_floor();partition();glassworks();console()
