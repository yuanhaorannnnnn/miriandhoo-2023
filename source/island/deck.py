"""The northern end cabin: side exposure, folding doors and the split edge."""
deckwood=[measured("Weathered teak • "+str(i),"wood_table_001",(0,1.8,.84),(.378,.006,0),a,b,.52,.00067,(i*.373,i*.27)) for i,(a,b) in enumerate([("73533e","c89770"),("825e46","c89b74"),("916c4e","c79b76"),("906c51","c19770")])]
# The 2023 guest deck has silver-grey, bleached boards. Other decks retain their own tone.
walkwhite=[measured("Silver teak / "+str(i),"brown_planks_03",(0,.7212,.163),(.5789,.001,0),a,b,.521,.00086,(-.027+i*.1,.216*i)) for i,(a,b) in enumerate([('756c5e','c8c3b3'),('645d53','c1bba9'),('80796b','d2cbbf'),('7a766c','cec9bf'),('615f59','d5d0c4')])]
# A little soft graining along the deep reveal of the window
leather=mat("Powder coated graphite","1c1b1d",.31,.39)
slab=mat("White-cast cement • trowelled","dedbd2",.581,0,"f9f8f2",(32,32,21),.0016)
salt=mat("Tidal markings","594c3f",.47,0,"aca792",(11,11,34),.032)
ironbark=mat("Marine piles • tarred","231f1c",.553,0,"645548",(14,14,2),.021)
pooltile=mat("Aquamarine • shadow","50a7b7",.338,0,"9bd8dd",(9,9,5),.0051)
refracted_light(next(t for t in nt.nodes if t.type=='VALTORGB'),tc,2.73,.53)
seatpad=spun("Weatherproof canvas","e2dfd6","f2efe4",168)
towel=spun("Terry cotton","f1f1e7","fffffc",371)
tpool=liquid_surface("Infinity • pool",[(1.4,.022,2.68),(7.1,.0057,2.382),(29,.0018,1.156)],False,.198)
def angle_shower(x,y,z):
 pipe(spline([(x,y,.31),(x,y,2.17),(x-.011,y,2.256),(x-.092,y,2.329),(x-.232,y,2.351),(x-.411,y,2.35),(x-.446,y,2.27)],7),.013,silver)
 cyl((x-.446,y,2.258),.121,.027,silver,42)
 cyl((x-.446,y,2.243),.115,.005,carbon,42)
 for zz in [.39,1.,1.987]:
  rod((x,y,zz),(x+.108,y,zz),.027,steel,14)
 rod((x-.077,y,1.03),(x+.081,y,1.03),.056,silver,24)
 rod((x-.093,y-.02,1.03),(x-.093,y-.127,1.06),.009,silver)
 pipe(spline([(x,y,1.),(x-.036,y-.08,.759),(x-.076,y-.19,.461),(x-.063,y-.313,.446),(x-.068,y-.404,.792),(x-.07,y-.336,1.34)]),.008,steel)
 rod((x-.07,y-.336,1.34),(x-.08,y-.31,1.56),.017,steel)
def ladder():
 for x in [-7.545,-6.96]:
  pts=[(x,11.201,.013),(x,11.203,.634),(x,11.219,.719),(x,11.308,.815),(x,11.431,.851),(x,11.855,.828),(x,12.181,.664),(x,12.301,.399),(x,12.371,.161)]
  pipe(spline(pts,7)+[(x,13.263,-3.562)],.024,steel,n=18)
  for y,z in [(11.201,.017),(12.37,.137)]:
   cyl((x,y,z),.059,.037,silver,28)
  rod((x,12.111,-.295),(x,12.467,-.295),.0215,silver,14)
 for j in range(1,14):
  z=.099-j*.267;y=12.371+.24*(.161-z)
  box((-7.253,y,z),(.629,.124,.026),steel)
  for t in [-1,0,1]:box((-7.253,y+t*.033,z+.014),(.532,.014,.006),carbon)
def sunbed(C,roll):
 for sign in [-1,1]:
  x=.329*sign
  pipe(spline([(x,-.857,.035),(x,-.76,.134),(x,-.571,.281),(x,-.419,.304),(x,.609,.306),(x,.733,.281),(x,1.037,.025)],7),.0195,leather,C,12)
  rod((x,-.815,.491),(x,-.527,.251),.0195,leather,12,C)
  rod((x,-.979,.606),(x,-.28,.303),.0145,leather,12,C)
  rod((x,-.351,.294),(x,-.571,.462),.0115,steel,10,C)
  cyl((0,0,0),.041,.033,leather,20,C@T(x,-.829,.049)@R(pi/2,'Y'))
  cyl((0,0,0),.015,.037,silver,16,C@T(x,-.829,.049)@R(pi/2,'Y'))
 for y in (-.493,.526,.828):rod((-.32,y,.295),(.32,y,.295),.014,leather,10,C)
 fillet(C,(0,.382,.343),(.717,1.391,.061),.027,leather)
 fillet(C,(0,.382,.417),(.757,1.416,.116),.034,seatpad)
 ring((0,.382,.442),.756,1.418,.037,0,.0029,flax,C)
 D=C@T(0,-.302,.409)@R(-.409)
 fillet(D,(0,-.359,-.055),(.724,.753,.065),.024,leather)
 fillet(D,(0,-.365,.014),(.755,.763,.116),.033,seatpad)
 ring((0,-.364,.043),.756,.767,.036,0,.003,flax,D)
 if roll:
  D=C@T(-.029,.779,.573,.058)@R(pi/2,'Y')
  cyl((0,0,0),.099,.535,towel,45,D)
  for z in [-.268,.268]:
   pipe([(.002*t*cos(t),.002*t*sin(t),z) for t in np.linspace(.5,48.95,308)],.0044,flax,D,n=7)
  for z in [-.202,.198]:
   cyl((0,0,z),.1005,.018,flax,45,D)
def terrace(X):
 start(X)
 for xx in (-7.811,-4.253,-.652,3.676,7.699):
  for yy in (.613,5.795,9.689,11.768):
   startz=-1.236 if yy>10 and xx>-.81 else -.316
   rod((xx,yy,-6.704),(xx,yy,startz),.164,ironbark,18)
   cyl((xx,yy,-2.326),.173,.497,salt,18)
  # The deck beams stop at the inner wall of the pool.
  length=12.114 if xx<-.75 else 9.898
  box((xx,length/2,-.272),(.212,length,.348),ironbark)
 for y in (.166,1.398,6.829,9.726):
  box((0,y,-.238),(15.99,.233,.247),ironbark)
 box((-4.342,11.856,-.31),(7.224,.284,.41),ironbark)
 for y in (10.298,11.819):box((3.54,y,-1.336),(8.629,.222,.206),ironbark)
 # fascia at left and slotted protective boards under the end bedroom
 for z in [-.095,-.224,-.355,-.481,-.608]:
  box((-4.411,12.104,z),(7.192,.052,.102),pick(deckwood))
  box((-7.96,6.015,z),(.063,12.12,.102),pick(deckwood))
  box((0,.028,z),(15.912,.064,.092),pick(deckwood))
 for x in np.arange(-7.96,-.708,.563):box((x,12.041,-.345),(.058,.064,.61),walnut)
 # Deck laid in short runs with staggered joints
 runs=[]
 box((0,.68,-.118),(16,1.36,.089),umber)
 box((0,8.432,-.09),(16.0,2.93,.057),umber)
 box((-4.39,11.003,-.091),(7.22,2.23,.057),umber)
 for ymin,ymax,num in [(0,1.398,12),(6.972,9.927,21),(9.927,12.123,16)]:
  dy=(ymax-ymin)/num
  for i in range(num):
   y=ymin+(i+.5)*dy
   right=7.896 if y<9.936 else -.876
   left=-7.99
   while left<right-.007:
    x=min(right,left+U(2.035,4.124))
    if right-x<.359:x=right
    pick(walkwhite)  # keep the old deterministic stream for the rest of the site
    run_board(runs,((left+x)/2,y,-.0362),(x-left-.0038,dy-.004,.069),roomdeck,x_along=True);left=x
 for i in range(37):
  y=7.043+i*.14065 if i<21 else 9.997+(i-21)*.13725
  for x in (-7.89,-6.31,-4.08,-2.21,-.927,1.38,3.42,5.675,7.411):
   if x>-.84 and y>9.85:continue
   cyl((x,y,-.001),.0042,.002,walnut,8)
 # Two additional courses up to the pool's inner coping. These increase
 # the dry strip without changing the overall platform extent.
 for j in range(2):
  y=9.997+j*.1395
  for a,b in [(-.876,1.603+j*.566),(1.603+j*.566,4.887+j*.681),(4.887+j*.681,7.891)]:
   run_board(runs,((a+b)*.5,y,-.0362),(b-a-.004,.134,.069),roomdeck,x_along=True)
  for x in [1.38,3.42,5.675,7.411]:cyl((x,y,-.001),.0042,.002,walnut,8)
 box((3.557,10.082,-.167),(8.681,.447,.231),umber)
 grain_coordinates(finish('146 / Deck • open joints and slatted skirt',.0016),runs)
 start(X)
 # Hotel inventory p.9, net plan 8.35 x 1.64 metres. Distinguish the
 # water aperture from the ledge over which water travels to the trough.
 cx=3.53;cy=11.168
 box((cx,cy,-1.183),(8.715,2.037,.177),slab)
 box((3.6215,10.237,-.554),(8.533,.222,1.113),slab)
 box((-.7605,11.054,-.55985),(.231,2.248,1.12),slab)
 box((7.791,cy,-.543),(.172,2.042,1.125),slab)
 box((cx,12.11,-.593),(8.351,.244,1.122),slab)
 box((cx,12.101,-.079),(8.351,.226,.088),slab)
 box((cx,12.234,-.167),(8.316,.013,.25),window)
 box((cx,11.998,-.084),(8.32,.02,.096),slab)
 box((cx,cy,-1.087),(8.35,1.64,.026),pooltile)
 for j in range(4):
  box((-.4815+j*.327,cy,-.641-j*.109),(.327,1.638,.906-.218*j),slab)
  box((-.329+j*.327,cy,-.187-j*.218),(.016,1.627,.002),plaster)
 for j in range(12):
  x=.671+j*.575
  box((x,cy,-1.068),(.004,1.64,.004),plaster)
 for j in range(5):
  box((cx,11.986,-.356-j*.151),(8.232,.016,.016),milk)
 for x in (.269,2.425,4.732,7.093):
  rod((x,10.348,-.334),(x,10.372,-.334),.071,steel,28)
  rod((x,10.372,-.334),(x,10.378,-.334),.051,milk,28)
 water=basin("146 / Ripple • infinity",X,(-.645,7.705,10.348,11.988),-.023,tpool,.00331,169,55,1.291)
 water['Clear length']=8.35;water['Clear width']=1.64
 box((cx,12.112,-.032),(8.343,.249,.009),tpool)
 finish('146 / Infinity • submerged steps and glass spillway',.0031)
 start(X)
 box((7.946,6.042,1.304),(.163,12.164,2.688),plaster)
 box((7.903,4.13,3.238),(.165,5.618,1.226),plaster)
 box((7.957,6.058,2.671),(.189,12.156,.046),slab)
 box((7.215,9.135,.009),(1.268,1.397,.023),stone)
 for j in range(15):
  box((6.657+j*.0787,9.111,.037),(.0716,1.327,.054),slab)
  for y in [8.595,9.627]:cyl((6.657+j*.0787,y,.065),.0046,.002,steel,8)
 angle_shower(7.769,9.112,0)
 ladder()
 finish("146 / Swim ladder • shower and privacy wall",.002)
 start(X)
 for sign in [-1,1]:
  sunbed(T(-3.817+.791*sign,8.943,0,.014*sign),False)
 fillet(I,(-3.817,8.112,.411),(.374,.429,.043),.014,walnut)
 for x in [-3.967,-3.667]:
  for y in [7.967,8.26]:
   rod((x,y,0),(x,y,.392),.012,leather,10)
 finish('146 / Daylight • reclining pair')
def back(X,end):
 start(X)
 # Timber-clad rear perimeter and recessed main entrance.
 for x1,x2 in [(-7.951,-3.395),(-2.161,7.966)]:
  box(((x1+x2)/2,1.352,1.658),(x2-x1,.182,3.316),plaster)
  box(((x1+x2)/2,1.245,1.48),(x2-x1,.041,2.96),oak)
 for x in [-3.404,-2.151]:box((x,1.327,1.28),(.114,.238,2.56),walnut)
 box((-2.791,1.343,2.803),(1.219,.274,.631),oaklight)
 box((-3.341 if end else -2.792,1.917 if end else 1.367,1.222),(.072,1.15,2.444) if end else (1.151,.072,2.444),oak)
 # Curved grille: narrow vertical splines, several horizontal braces, open bay for entry.
 for l,h in [(-7.91,-4.34),(-1.551,7.592)]:
  for z in [.167,.645,1.09,1.533,1.977,2.423]:
   yy=.449-.386*sin(z*pi/2.772)
   box(((l+h)*.5,yy,z),(h-l,.071,.073),walnut)
  for x in np.arange(l,h,.835):
   rows=[]
   for z in np.linspace(.014,2.812,29):
    yy=.436-.387*sin(z*pi/2.772)
    rows.append([(x+dx,yy+dy,z) for dx,dy in [(-.041,-.057),(.041,-.057),(.041,.057),(-.041,.057)]])
   grid(rows,walnut,True,True)
  for x in np.arange(l+.129,h,.136):
   box((x,1.176,1.442),(.059,.096,2.885),oak)
 for y in [1.298,6.916]:box((0,y,3.73),(15.98,.176,1.695),oak)
 if not end:
  box((-7.914,4.19,1.918),(.158,5.709,3.857),slab)
  # Neutral inner shades and layered doors instead of a flat opaque blocker.
  box((0,3.95,1.35),(15.81,.118,2.741),umber)
  box((0,4.136,-.103),(15.947,5.656,.202),maple)
  for x in [-7.882,-4.303,-.598,3.889,7.786]:
   box((x,6.951,1.53),(.196,.234,3.069),oaklight)
   for j in range(5):
    cyl((x+(j-2)*.072,6.546,1.426),.055,2.841,drape2)
  for x1,x2 in [(-7.855,-4.372),(-4.221,-.672),(-.458,3.766),(4.0,7.79)]:
   for j in range(3):
    x=x1+(x2-x1)/3*j
    box((x,6.946,1.394),(.069,.068,2.802),oak)
    grid([[(u,6.947,z) for u in (x,x+(x2-x1)/3)] for z in (.0,2.898)],window)
  box((0,6.938,2.942),(15.91,.196,.218),walnut)
 finish("146 / Arrival • curved privacy screen",.003 if end else 0)
def roof_shell(X):
 start(X)
 # Cedar shingles laid on bent steel ribs
 tilem=[mat("Shingle • "+str(i),a,.712,0,b,(12,15,15),.009) for i,(a,b) in enumerate([('392420','694136'),('3c2522','6d493a'),('382420','654539'),('442b22','714338')])]
 def at(x,a,i=0):
  # The front eave occupies much less of the sky on the pool side.
  t=a*.856 if a>0 else a
  return (x,4.147+((4.379 if a>0 else 4.93)+i)*sin(t),2.26+(2.84+i)*cos(t))
 grid([[at(x,a,-.04) for x in [-8.085,8.085]] for a in np.linspace(-1.471,1.465,67)],maple)
 for x in [-7.991,7.991]:
  side=copysign(1,x)
  # A powder-coated reveal and a timber shadow line at the end glazing.
  u0=x+.036*side
  box((u0,4.117,2.811),(.105,5.568,.099),carbon)
  box((u0,4.117,2.768),(.11,5.578,.021),walnut)
  for q in (1.296,6.902):
   box((u0,q,3.593),(.085,.072,1.564),walnut)
  # Segmented zinc coping returns over the shingle edges.
  for a,b in zip(np.linspace(-1.468,1.46,32)[:-1],np.linspace(-1.468,1.46,32)[1:]):
   grid([[at(x+.122*side,u,k) for k in (-.052,.058)] for u in np.linspace(a+.00058,b-.0005,5)],carbon)
  for k in (-.047,.051):pipe([at(x+.131*side,y,k)for y in np.linspace(-1.469,1.463,91)],.0086,umber,n=7)
  grid([[(x,at(x,a,-.025)[1],z) for z in [2.788,at(x,a,-.011)[2]]] for a in np.linspace(-.637,.887,53)],plaster)
  grid([[(x,at(x,a,-.029)[1],z) for z in [3.122-.111*cos(a),at(x,a,-.02)[2]]] for a in np.linspace(.883,1.409,47)],umber)
  grid([[at(x,a,r) for r in [-.063,.062]] for a in np.linspace(-1.471,1.465,59)],umber)
 for x in np.linspace(-7.802,7.802,21):
  grid([[at(x+dx,a,r) for dx,r in [(-.053,-.054),(-.053,-.188),(.053,-.188),(.053,-.054)]] for a in np.linspace(-1.447,1.422,43)],carbon,True,True)
 for j in range(-27,27):
  a=j*.0543;b=a+.0543
  off=-.116 if j%2 else 0
  for i in range(66):
   x=max(-8.126,-8.126+i*.251+off);xx=min(8.126,-8.126+(i+1)*.251+off)
   if x>=8.125:break
   d=U(.026,.031)
   edge1=d+.015 if j<0 else d;edge2=d if j<0 else d+.015
   grid([[at(x,ai,k),at(xx-.001,ai,k)] for ai,k in [(a,.0),(a,edge1),(b,edge2),(b+.0003,-.02)]],pick(tilem),False)
 for a in [-1.464,1.463]:
  rod(at(-8.115,a),at(8.116,a),.036,umber)
 finish("146 / Double-shell shingled roof")
group("146  /  Outlook")
remove('02',('Vault','Deck • timber','For two'))
terrace(H);back(H,True);roof_shell(H)

