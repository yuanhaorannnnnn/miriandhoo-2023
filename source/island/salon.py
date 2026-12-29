"""Living room / seating, diamond weave, hanging lanterns and ceramic fretwork."""
sisal=mat('Lacquered cane','251b15',.316,0,'3d2b1e',(19,18,61),.00038)
reed=mat('Cane • satin black','1b1715',.36,0,'382920',(24,16,31),.00032)
indigo=spun('Denim','103047','1d4660',212)
suede=spun('Felt • graphite','514846','716059',194)
turquoise=mat('Bisque glaze','19737c',.25,0,'58b4b1',(57,52,67),.00058)
alabaster=mat('Ivory stoneware','ada093',.185,0,'ebdfb7',(32,41,43),.00022)
def diningchair(B):
 for i in [-1,1]:
  for j in [-1,1]:
   beam((i*.22,j*.214,.007),(i*.204,j*.193,.432),.035,.034,reed,B)
   cyl((i*.22,j*.214,.005),.016,.01,reed,16,B)
  beam((i*.201,-.197,.347),(i*.238,-.178,.652),.032,.028,reed,B)
  beam((i*.201,.183,.394),(i*.239,.178,.661),.031,.029,reed,B)
  beam((i*.239,-.18,.647),(i*.239,.18,.647),.031,.031,reed,B)
  box((0,.192*i,.393),(.416,.031,.046),reed,B)
  box((i*.198,0,.393),(.031,.408,.045),reed,B)
 fillet(B,(0,0,.443),(.45,.435,.079),.027,suede)
 ring((0,0,.458),.451,.436,.026,0,.0026,reed,B)
 # two families of strands woven on a flared cylindrical backrest
 def pt(u,v,t=0):
  a=(u-.5)*2.508
  r=.237+.014*v+.008*sin(v*pi)+t
  return B@V((r*sin(a),-.011-r*cos(a)-.032*v,.437+.413*v))
 for v in [0,1]:
  pipe([pt(t,v) for t in np.linspace(0,1,43)],.013,reed)
 for u in [0,1]:
  pipe([pt(u,t) for t in np.linspace(0,1,9)],.009,reed)
 for sign in [-1,1]:
  for i in range(-8,25):
   phase=i/17
   vv=sorted(min(1,max(0,(t-phase)/(.434*sign))) for t in (0,1))
   if vv[-1]-vv[0]<.05:continue
   for off in [-.006,.006]:
    pts=[]
    for v in np.linspace(vv[0],vv[1],max(3,ceil(48*(vv[1]-vv[0])))):
     u=phase+sign*v*.434+off
     pts.append(pt(u,v,.0044*cos(v*pi*14.756+pi*i)*sign))
    pipe(pts,.00343,reed if sign>0 else sisal,n=5)
def dropshade(x,y,z,sc=1):
 B=T(x,y,z)@Matrix.Scale(sc,4)
 cyl((x,y,(3.742+z)/2),.0047,3.742-z,carbon)
 def f(t,i,sign):
  a=t*2.87*sign+i*tau/18
  r=.027+.116*(cos(t*3.04)*.5+.5)**2+.012*abs(t)**4
  return B@V((r*cos(a),r*sin(a),t*.332))
 for j in [-1,1]:
  for i in range(18):
   pipe([f(t,i,j) for t in np.linspace(-1,1,52)],.0023,gold if i%2 else zinc,n=6)
  cyl((0,0,.264*j),.032,.021,gold,24,B)
 lathe((0,0,0),[(0,-.057),(.037,-.046),(.044,.006),(.021,.057),(.011,.101)],emit,26,B)
 cyl((0,0,.149),.015,.135,gold,16,B)
def vessel(B,r,h,pattern=12,metalhandle=True):
 # real through-openings, lip and thin internal wall, resting on a turned foot
 body=lambda p: r*(.634+.38*sin(pi*p)**.886-.19*p**3)
 for i in range(pattern):
  for j in range(4):
   gap=tau/pattern;z0=.074+.217*j
   # border patch formed by four strips around a lozenge-shaped opening
   outside=[];inside=[]
   n=16
   for k in range(n):
    a=k*tau/n+pi/4;f=1/max(abs(cos(a)),abs(sin(a)))
    outside.append((.5+.5*cos(a)*f,.5+.5*sin(a)*f))
    inside.append((.5+.213*cos(a)*(.84+.25*sin(a)),.5+.292*sin(a)))
   rows=[]
   for ringrow,rad in [(outside,0),(inside,.004),(inside,-.059),(outside,-.08)]:
    row=[]
    for u,v in ringrow:
     t=z0+v*.217
     a=gap*(i+u+(j+v)*.37)
     radius=body(t)+rad*r
     row.append(B@V((radius*cos(a),radius*sin(a),h*t)))
    rows.append(row)
   grid(rows,turquoise,True,True)
 lathe((0,0,0),[(0,0),(.61*r,0),(.66*r,.021*h),(body(.074),.074*h)],turquoise,48,B)
 lathe((0,0,0),[(body(.942),.942*h),(.515*r,.964*h),(.611*r,.983*h),(.61*r,h),(.45*r,h),(.385*r,.937*h)],alabaster,48,B)
 if metalhandle:
  pipe([B@V((r*.625*cos(a),r*.996*sin(a),h*(.914-.243*sin(a)))) for a in np.linspace(0,pi,26)],.0025,carbon,n=6)
def sofa_seat(B,width,depth):
 for i in (-1,1):
  for j in (-1,1):
   box((i*(width/2-.112),j*(depth/2-.081),.078),(.09,.086,.156),ebony,B)
 box((0,0,.174),(width,depth,.116),walnut,B)
 box((0,-depth/2+.055,.524),(width,.11,.745),walnut,B)
 fillet(B,(0,.031,.346),(width-.037,depth-.1,.224),.042,flax)
 ring((0,.03,0),width-.041,depth-.104,.056,.4,.0039,sofa,B)
 fillet(B,(0,-depth/2+.191,.658),(width-.052,.204,.565),.055,flax)
 ring((0,0,0),width-.068,.548,.059,0,.0034,sofa,B@T(0,-depth/2+.266,.658)@R(pi/2))
def smooth_stool(B):
 lathe((0,0,0),[(0,0),(.15,.002),(.165,.012),(.138,.028),(.075,.064),(.065,.111),(.062,.489)],ebony,36,B)
 for i in range(5):
  C=B@T(.012*cos(4*i),.011*sin(4*i),.086+i*.101,i*.57)@R((-1)**i*.149)
  r=.185+.041*(i==4)
  lathe((0,0,0),[(.061,-.061),(r*.786,-.042),(r*.943,-.017),(r,-.004),(r,.006),(r*.936,.023),(.018,.025),(0,.022)],walnut,46,C,.926)
def flowers(B):
 lathe((0,0,0),[(0,0),(.066,.002),(.074,.079),(.049,.125),(.045,.134),(.042,.134),(.036,.082)],alabaster,42,B)
 leaves=oldmat('Chlorophyll')
 for j in range(18):
  a=j*2.39
  r=U(.024,.115)
  p=V((r*cos(a),r*sin(a),U(.19,.314)))
  rod((0,0,.067),p,.00145,leaves,6,B)
  for k in range(5):
   C=B@T(*p,k*tau/5)@R(-.33,'Y')
   grid([[C@V((.024*t,.0087*u*sin(t*pi)**.61+.0024*t*t,.0036*sin(pi*t)+.0033*u*t+.0027*(u**2)*sin(pi*t))) for u in np.linspace(-1,1,5)] for t in np.linspace(.004,.992,12)],snow)
  lathe((p.x,p.y,p.z),[(.003,0),(.0028,.002),(0,.004)],gold,14,B)
  for k in (-1,1):
   C=B@T(*(p*.7),a+k*1.31)@R(-U(-.21,1.2),'Y')
   grid([[C@V((t*.087,f*.018*sin(t*pi),.024*sin(t*pi)-.011*f*f)) for f in (-1,0,1)] for t in np.linspace(0,1,7)],leaves)
def salon():
 start(H)
 C=T(-5.986,2.09,0)
 sofa_seat(C,2.232,.931)
 for k in [-1,1]:
  fillet(C,(k*1.047,.077,.512),(.171,.773,.267),.048,flax)
 finish('146 / Loveseat',.004)
 start(H)
 for j in [-1,1]:
  oxford(C@T(j*.635,-.018,.652,j*.154)@R(.179)@R(-.065*j,'Y'),.497,.486,.179,indigo,73+j,.005,indigo,.83)
  oxford(C@T(j*.567,.111,.64,j*.093)@R(.24),.68,.428,.136,sofa,23+j,.0028,sofa,.66)
 finish('146 / Washed linen pillows')
 start(H)
 C=T(-4.802,4.276,0)
 sofa_seat(C,.941,2.123)
 oxford(C@T(.029,-.661,.669,.019)@R(.334),.513,.484,.186,textile,151,.006,textile,.96)
 lathe((-4.07,4.107,0),[(0,0),(.139,0),(.154,.012),(.155,.523),(.153,.54),(.13,.547),(0,.547)],ebony,48)
 smooth_stool(T(-5.69,2.898,0))
 finish('146 / Daybed and turned tables')
 start(H)
 x,y=-2.343,5.367
 lathe((x,y,.764),[(.02,-.035),(.674,-.034),(.695,-.016),(.695,.002),(.682,.008),(.012,.008),(0,.008)],ebony,88)
 for j in range(3):
  B=T(x,y,0,j*tau/3+.721)
  rod((.416,0,.009),(.149,0,.739),.0223,walnut,18,B,.042)
  cyl((.416,0,.006),.021,.012,ebony,20,B)
  rod((.212,0,.346),(0,0,.346),.015,walnut,12,B)
 for a in [.014,-pi/2+.096,pi/2-.105]:
  diningchair(T(x,y,0,a)@T(0,-.973,0,U(-.086,.082)))
 diningchair(T(-6.544,5.89,0,pi/2+.049))
 dropshade(x,y,2.178)
 finish("146 / Cane • Venetian dining set")
 lamp((x,y,2.141),5,.141,H,(1,.732,.466))
 start(H)
 # Shell vessel and pierced pottery on both sides of the glazing
 lathe((x,y,.771),[(0,0),(.084,.004),(.134,.066),(.132,.085),(.122,.08),(.103,.041),(.026,.017),(0,.017)],ebony,52)
 lathe((x,y,.771),[(.132,.072),(.132,.079)],gold,52)
 for j in [-1,1]:vessel(T(-1.409+j*.107,6.748,.404,pi/3+.26*j),.098-.015*j,.271-.044*j)
 box((-4.48,2.431,.287),(.63,.673,.574),walnut)
 for j in [-1,1]:vessel(T(-4.527+j*.113,2.375,.577,j*.65),.119-.013*j,.321+.053*j)
 flowers(T(-1.959,3.102,.9615))
 x0,y0=-7.63,5.652
 cyl((x0,y0,.792),.083,.052,ebony)
 pipe([(x0,y0,.81),(x0,y0,1.15),(x0-.011,y0+.043,1.204),(x0+.03,y0+.21,1.21)],.007,carbon)
 cyl((x0+.033,y0+.213,1.214),.091,.04,carbon,24)
 finish("146 / Celadon • cutwork and frangipani")
group("146  /  Sitting room")
salon()
