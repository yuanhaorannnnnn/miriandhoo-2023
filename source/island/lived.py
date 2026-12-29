"""Small fittings anchored in the visitor photographs. No photographs are used as textures."""
group("146  /  Corals & service")
deepblue=mat("Azure ground","11436c",.51,0,"347fb7",(17,1,16),.003)
ringblue=mat("Enamel • blue","235687",.484,0,"4d90bc",(20,16,19),.002)
carmine=mat("Espresso enamel","721204",.244,.2,"bd3027",(2,3,3))
def artisan():
 start(H)
 # Original loop relief, suggested by the blue-and-gold artwork in the sitting room.
 C=T(-5.964,1.575,1.802)
 box((0,0,0),(2.319,.061,1.086),ebony,C)
 box((0,.034,0),(2.083,.019,.876),deepblue,C)
 for j in (-1,1):
  box((0,.058,.447*j),(2.128,.049,.024),carbon,C)
  box((j*1.054,.058,0),(.025,.051,.9),carbon,C)
 finish('146 / Atoll • frame',.003)
 start(H)
 # Packing by rejection, fixed seed. Variation in diameter and projection casts real shadows.
 local=random.Random(157);rings=[]
 for r in [local.uniform(.06,.114) for _ in range(69)]+[local.uniform(.021,.057) for _ in range(298)]:
  for i in range(42):
   x=local.uniform(-1.026+r,1.026-r);z=local.uniform(-.437+r,.437-r)
   if all((x-u)**2+(z-v)**2>(r+t+.004)**2 for u,v,t in rings):break
  else:continue
  rings.append((x,z,r));D=C@T(x,.055,z)@R(-pi/2)
  w=.0028 if r<.06 else .0049
  lathe((0,0,0),[(r-w,0),(r,0),(r,.029),(r-w,.029),(r-w,0)],gold,32,D)
  if local.random()<.2:cyl((0,0,.002),r-.004,.005,gold if r>.07 else ringblue,32,D)
 finish('146 / Atoll • individual circles')
 start(H)
 for x in (-7.401,-4.565):
  y=1.619 if x<-4.3 else 2.967
  box((x,y,2.02),(.067,.111,.132),carbon)
  cyl((x,y+.034,2.02),.047,.224,carbon,32)
  for sign in (-1,1):cyl((x,y+.034,2.02+sign*.111),.041,.006,lin,28)
  for sign in (-1,1):
   o=lamp((x,y+.038,2.02+sign*.125),4.48,.046,H,(1,.591,.281),'SPOT')
   o.data.spot_size=1.012;o.data.spot_blend=.81
   o.rotation_euler=(H.to_3x3()@V((0,.137,-sign))).to_track_quat('Z','Y').to_euler()
 # Integrated alcove, x [-2.135,-.492]. One worktop with unobstructed 37 cm working depth.
 box((-1.313,3.058,.474),(1.581,.355,.82),walnut)
 box((-1.313,3.049,.032),(1.497,.279,.064),ebony)
 for x in (-1.71,-.916):
  box((x,3.244,.476),(.783,.022,.806),ebony)
  box((x,3.27,.748),(.198,.017,.012),steel)
  for j in (-1,1):box((x+.084*j,3.261,.748),(.009,.02,.012),steel)
 box((-1.313,3.082,.923),(1.643,.411,.077),marble)
 slats(I,(-1.313,2.899),1.643,.962,2.787,.041,.024,.034,umber)
 box((-1.313,2.989,2.242),(1.643,.218,.05),walnut)
 box((-1.313,3.065,2.214),(1.528,.014,.006),lin)
 softbox(H,(-1.319,3.062,2.207),(-1.32,3.115,.979),1.392,.042,4.76,(1,.695,.434))
 finish("146 / Beverage joinery",.0027)
 start(H)
 for x in (-4.014,-3.896,-3.778):flacon(T(x,2.97,.89904),1.186)
 # A lever press in chrome. Brackets connect both containers to the upright rod.
 x,y=-.762,3.096
 lathe((x,y,.9615),[(0,0),(.075,0),(.081,.013),(.063,.019),(.039,.021),(.003,.022)],silver,44)
 rod((x-.071,y,.972),(x-.071,y,1.451),.012,steel,25)
 lathe((x,y,1.131),[(.018,.001),(.072,.079),(.07,.087),(.035,.055),(.01,.024)],silver,44)
 lathe((x,y,1.269),[(0,0),(.055,.031),(.068,.069),(.051,.074),(0,.085)],silver,45)
 for z in (1.175,1.312,1.378):
  cyl((x-.071,y,z),.017,.032,silver,30)
  rod((x-.071,y,z),(x-.042,y,z),.011,steel,22)
 rod((x-.07,y,1.377),(x+.031,y,1.387),.014,silver)
 cyl((x,y,1.365),.011,.052,steel,22)
 rod((x-.067,y,1.391),(x-.177,y,1.629),.009,silver)
 rod((x-.177,y,1.629),(x-.24,y,1.744),.012,ebony,19)
 rod((x-.24,y,1.744),(x-.242,y,1.749),.012,silver,20)
 # Espresso head, steam slots and free-standing cup tray.
 B=T(-1.677,3.064,.9615)
 fillet(B,(0,0,.1225),(.164,.209,.245),.035,carmine)
 fillet(B,(0,.083,.169),(.103,.137,.125),.025,carbon)
 cyl((0,.126,.105),.017,.035,silver,24,B)
 cyl((0,.126,.089),.007,.014,steel,24,B)
 fillet(B,(0,.135,.009),(.13,.149,.018),.007,carbon)
 for j in range(10):box((-.05+j*.0111,.155,.019),(.006,.098,.002),zinc,B)
 for sig in (-1,1):
  cyl((sig*.037,.062,.245),.009,.006,carbon,24,B)
  rod((sig*.042,.083,.212),(sig*.042,-.037,.254),.0055,steel,18,B)
 rod((-.048,-.037,.254),(.048,-.037,.254),.007,carbon,24,B)
 for x in [-1.452,-1.278]:
  B=T(x,3.138,.9615,.12+.07*(x<-1.38))
  lathe((0,0,0),[(0,0),(.034,0),(.067,.009),(.065,.012),(.036,.005),(0,.005)],milk,38,B)
  lathe((0,0,.005),[(.0,.0),(.022,.0),(.035,.014),(.043,.067),(.041,.071),(.038,.07),(.029,.017),(.004,.012)],milk,38,B)
  pipe([(.037+.025*sin(t),0,.045+.018*cos(t)) for t in np.linspace(0,pi,21)],.0047,milk,B,n=11)
 for j in range(4):
  bb=T(-1.135+(j%2)*.084,3.045+(j//2)*.092,.9615)
  lathe((0,0,0),[(0,0),(.027,0),(.032,.09),(.031,.093),(.029,.092),(.025,.009),(0,.008)],brume,36,bb)
 # The cups and hardware all sit on the same veined stone, as does the vase.
 # Inset shelf lights and travel books
 for x in (.19,3.121):
  box((x,2.969,.537),(.481,.017,.011),lin)
  softbox(H,(x,3.022,.522),(x,3.367,.428),.33,.034,1.4,(1,.542,.182))
 # a couple of books on the table beneath the perforated lanterns
 for j in [0,1]:
  B=T(-4.471,2.616,.589+j*.03,-.173*j)
  box((0,0,0),(.242,.156,.024),news,B)
  for sig in (-1,1):box((0,0,.013*sig),(.246,.16,.003),tealbook,B)
 finish("146 / Espresso, press and travel books")
 # reflections at the observation glass and soffit
 for x in [1.639,-2.436]:
  softbox(H,(x,4.39,3.151),(x,3.932,3.693),2.512,1.477,72,(1,.545,.291))
 softbox(H,(-6.087,4.213,-2.475),(-6.022,4.114,-4.929),4.684,4.89,658,(.619,.969,1))
 softbox(H,(-4.55,6.937,-2.484),(-3.65,7.714,-4.7),4.631,4.953,727,(.733,1,.984))
 softbox(H,(-4.757,4.981,2.737),(-5.268,2.46,.582),1.934,.932,158,(.822,.913,1))
tealbook=mat('Bookcloth','43554a',.756)
artisan()

