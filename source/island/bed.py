"""Tailored linen, Oxford borders and a draping return, modelled in metres."""
def white_sateen():
 # Alternating directions of satin weave. The coordinate follows each turn at the mattress edge.
 ma=spun("Hotel linen • satin stripe",'e9ebf0','fbfcff',394,.564)
 a=node("Attribute",-934,473);a.attribute_name="SatinWidth"
 t=node('Math',-728,538);t.operation='MULTIPLY';t.inputs[1].default_value=tau/.0304;link(a,t,0,'Fac')
 wave=node('Math',-531,561);wave.operation='SINE';link(t,wave,0)
 ramp=node("ValToRGB",-352,644);el=ramp.color_ramp.elements
 el[0].position=0.;el[1].position=.29;el[0].color=(.94,.949,.976,1);el[1].color=(1,1,1,1);link(wave,ramp,0)
 original=next(n for n in nt.nodes if n.type=='VALTORGB' and n!=ramp)
 tint=node("MixRGB",-21,374);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
 link(original,tint,1);link(ramp,tint,2);link(tint,bs,0)
 gloss=node('Math',-262,474);gloss.operation='MULTIPLY_ADD';gloss.inputs[1].default_value=.073;gloss.inputs[2].default_value=.506
 link(wave,gloss,0);link(gloss,bs,'Roughness')
 return ma
damask=white_sateen()
def oxford(C,w,h,thick,m,seed=7,band=.032,edge=None,floppy=.48):
 # A sewn envelope with two pressure panels pinned together at the border.
 # A gently scalloped border surrounds the compressed volume.
 rr=random.Random(seed)
 folds=[]
 for side in range(4):
  for _ in range(14):
   folds.append((side,rr.uniform(-.94,.94),rr.uniform(-.69,.69),rr.uniform(.009,.062),
    rr.uniform(.048,.373),rr.uniform(-1.2,.84)))
 a=w*.5;b=h*.5;wu=1+band/a;hv=1+band/b
 u,v=np.meshgrid(np.r_[np.linspace(-wu,-1,5,endpoint=False),np.sin(np.linspace(-pi/2,pi/2,109)),np.linspace(1,hv,6)[1:]],np.r_[np.linspace(-hv,-1,5,endpoint=False),np.sin(np.linspace(-pi/2,pi/2,87)),np.linspace(1,hv,6)[1:]])
 x0=a*u*(1-.030*(1-(v/hv)**4)) + .004*np.sin(5*v+seed)*u**2
 z0=b*v*(1-.053*(1-(u/wu)**4)) + .006*np.sin(5*u+seed)*v**3
 corner=(abs(u*v)/(wu*hv))**3
 t=np.minimum(1-abs(u),1-abs(v))
 press=np.clip((1-u**2)*(1-v**2),0,1)**.318*(t>=0)
 crease=np.zeros_like(t)
 for k,at,incl,sig,fall,depth in folds:
  p,q=[(u,1-v),(u,1+v),(v,1-u),(v,1+u)][k]
  t2=np.maximum(q,0)
  width=sig+.08*t2
  dx=(p-at-incl*t2)/width
  crease+=depth*(1.-.74*dx*dx)*np.exp(-.612*dx*dx-t2*t2/fall**2)
 sway=(.008*np.sin(5*v+u+seed)+.006*np.cos(6*u+v*2.4)+.002*np.cos(11*v+3*u+seed))*np.maximum(abs(u)**1.8,abs(v)**1.5)
 seam=(.004*np.sin(7*v+seed)+.004*np.cos(u*5+seed)+.0015*np.sin(17*v+u+seed))*(1-press)+sway
 seam+=.024*np.sin(seed+1.4*u)*u**2-.014*v+.027*corner*np.sin(5*v+3*u)
 seam-=.052*np.exp(-((u+.16)**2/.18+(v-.922)**2/.14))*floppy
 loosening=1+floppy*.081*np.cos(4*u-5*v+seed)+.035*np.sin(6*u+seed)
 z0=z0-.019*floppy*np.maximum(v,0)*np.exp(-((u+.1)**2/.061))+.007*crease
 z0-=floppy*.011*np.exp(-((u-.6)**2/.061+(v-.871)**2/.037))
 z0=np.maximum(z0,-b-.008)
 amp=(thick*.5*press*loosening+.024*np.clip(press*2,0,1)*crease+.00165)
 # Under a flanged sham, a local depression and a soft tuck give the fill its weight.
 seam-=.032*floppy*np.exp(-((u+.39*cos(seed))**2/.196+(v-.19)**2/.249))
 z0-=.017*floppy*np.exp(-((u-.19*sin(seed))**2/.09+(v-.926)**2/.06))
 amp=np.maximum(amp,.00165)
 for sign in [-1,1]:
  y=seam+amp*sign
  xyz=np.stack([x0,y,z0],axis=2)
  rows=[[C@V(p) for p in row] for row in xyz.tolist()]
  grid(rows,m,True,False,sign>0)
  def loop(i):
   return rows[i][i:-i-1]+[row[-1-i] for row in rows[i:-i-1]]+rows[-1-i][-1-i:i:-1]+[row[i] for row in rows[-1-i:i:-1]]
  if sign<0:
   reverse=loop(0)
  else:
   front=loop(0)
   grid([reverse,front],m,True,True,True)
   pipe([.5*(a+b) for a,b in zip(front,reverse)],.00193,m,n=7,loop=True)
   pipe(loop(5),.00124,edge or m,n=6,loop=True)
   if band>.025:pipe(loop(3),.00085,m,n=6,loop=True)
def ss_x(t):return min(1,t*10.)
def bedding():
 start(H)
 # Mattress rests on a shallow upholstered base with inset feet.
 for x in [.723,1.62,2.584]:
  for y in [3.286,5.086]:cyl((x,y,.071),.046,.142,carbon)
 fillet(I,(1.65,4.184,.169),(2.046,2.117,.109),.025,sofa)
 fillet(I,(1.65,4.174,.394),(2.017,2.105,.359),.067,satin)
 ring((1.65,4.174,0),2.011,2.096,.093,.516,.006,snow)
 fillet(I,(1.65,3.006,.693),(2.337,.177,1.134),.043,sofa)
 finish("146 / Kiln frame · upholstered base")
 # Quality references show four standing pillows with a narrow oxford return.
 for j in range(2):
  for i in (-1,1):
   C=T(1.65+i*(.502-.052*j),3.218+j*.249,.849-j*.043,i*(.035+j*.031))@R(.204+.137*j)@R(i*(-.025+.077*j),'Y')
   start(H)
   oxford(C,.942-j*.115,.661-.081*j,.249+.022*j,down if j==0 else snow,16+j*24+i,.022+.019*j,piping if j else None,.69 if j else .45)
   finish('146 / Oxford pillow · '+str(j+1)+' '+str(i))
 # One continuous unfolded surface travels over the mattress edges.
 def wrap(val,stop,radius):
  arc=max(0,min(pi/2,(val-stop)/radius))
  drop=max(0,val-stop-pi*radius/2)
  return min(val,stop)+radius*sin(arc),radius*(1-cos(arc))+drop
 def drape(u,v,top=False):
  a=abs(u);b=v
  x,d=wrap(a,.977,.097 if not top else .111)
  y,e=wrap(b,5.183,.103)
  r=sqrt(d*d+e*e+1e-8)
  # Lay the surplus into a deep corner dart. A folded bed has a level bottom hem.
  edge=1-exp(-r*14)
  fold=exp(-((d-e)/.038)**2)
  fac=(1-exp(-d*26))*(1-exp(-e*26))
  x+=fac*(.016-.024*fold+.014*(e-d)) + edge*(.004*sin(v*10+2*u)+.003*sin(v*17.5-3*u))
  y+=fac*(.017-.015*fold+.021*(d-e))+.003*cos(u*11+.7)+.012*sin(u*1.78+1.7)+min(1,e*6)*(.006*sin(u*15)+.004*cos(u*8))
  fall=(d**10+e**10)**.1
  free=exp(-fall*11)
  zh=.673+.0081*cos(3.1*u-3.64*b)+.003*sin(7*u+4.1*b-.02*sin(u*3.8))+.002*sin(u*14-9*b)
  zh+=.0014*cos(16*u-21*b)+.00203*sin(23*u+8.9*b)
  zh+=.013*cos(u*1.92)*exp(-((b-3.908)/.237)**2)
  # Shallow tuck folds that relax on the upper third of the foot and side panels.
  edge_tension=(1-exp(-37*d))*(1-exp(-7*d))
  x+=edge_tension*(.016*sin(7*v+u)+.0064*cos(13.7*v+2.1*u)+.0035*sin(33*v+8*d))
  y+=(1-exp(-17*e))*(.011*sin(7.6*u+.9)+.005*cos(16.1*u-3.1*e))
  for c,ww,slope,mag in [(-.53,.043,.45,-.01),(.27,.032,-.26,.005),(.855,.069,-.283,-.016),(-.964,.022,.244,.011),(.82,.031,.128,.009),(.536,.082,.88,-.008),(-.28,.035,-.94,-.009)]:
   zh+=mag*exp(-((u-c-slope*(b-3.687))/ww)**2-((b-3.68)/.35)**2)
  zh+=.009*sin(14*v+2*u)*exp(-((a-1.05)/.18)**2)
  z=.645+(zh-.645)*(.5+.5*free)-fall*(1-.024*sin(5.9*v+u*3.2))-.008*exp(-((a-1.17)/.101)**2)
  crumple=.0039*sin(u*61+4.5*sin(6*v+2*u)+5.4*v)*sin(36*u+11.55*v)+.0013*sin(91*u+.7*sin(37*b)+8*v)
  ripple=.0022*sin(b*65+u*8+3*sin(5.5*u+11*b))
  z+=(.96*crumple+.77*ripple)*(.53+exp(-((b-4.13)/.251)**2))*free
  for s0,w0,m0,dx in [(-.34,.084,-.012,.27),(.57,.137,-.014,-.07),(.49,.056,.009,-.05),(.845,.034,-.009,.092),(-.622,.065,.011,.165)]:
   z+=m0*exp(-((u-s0-dx*(b-4.01))/w0)**2-((b-4.078)/.391)**2)*free
  x+=ss_x(d)*(.008*sin(8.2*v+4*d)+.003*sin(18.7*v-d))
  y+=ss_x(e)*(.012*cos(11.2*u+.1-3*e)+.006*sin(17*u+6*e))
  x+=(.65*ripple+.23*crumple)*ss_x(d)
  y+=crumple*.56*ss_x(e)
  if top:
   z+=.026+.012*cos((b-3.907)*12)+.006*sin(3*u+.755)
   y+=.09+.018*sin(4*u-.095)+.005*cos(12*u+v*2.14)
  return (1.65+copysign(x,u),y,z)
 start(H)
 us=np.linspace(-1.557,1.557,293)
 for a,b,m,top in [(3.617,5.783,damask,False),(3.517,4.067,dove,True)]:
  rows=[[drape(u,v,top) for u in us] for v in np.linspace(a,b,174 if not top else 61)]
  grid(rows,m)
  if top:
   # round the return, sew around the flap and inset the thin bronze thread
   grid([[(x,y-.016*sin(t),z-.022*(1-cos(t))) for x,y,z in rows[0]] for t in np.linspace(0,pi,12)],m,True,False,True)
   grid([[(x,y+.006*sin(t),z-.012*(1-cos(t))) for x,y,z in rows[-1]] for t in np.linspace(0,pi,9)],m)
   for dd,rr,mm in [(.071,.0034,piping),(.046,.0009,snow),(.145,.0021,dove)]:
    pipe([V(drape(u,b-dd,True))+V((.001*copysign(1,u),0,.00176)) for u in us],rr,mm,n=8)
   for row in (list(zip(*rows))[0],list(zip(*rows))[-1]):pipe(row,.003,snow)
  else:
   sewing=np.array([[u+.003*sin(v*5.2+u*7)+.011*cos(u*3.5-v*2.1) for u in us] for v in np.linspace(a,b,len(rows))],dtype="f").ravel()
   pipe(rows[-1],.0041,snow)
   pipe(rows[-3],.00108,dove)
   for j in (0,-1):pipe([row[j] for row in rows],.0038,snow)
 quilt=finish("146 / Heavenly · linen and selvedge")
 data=quilt.data.attributes.new(name='SatinWidth',type='FLOAT',domain='POINT')
 data.data.foreach_set('value',np.pad(sewing,(0,len(quilt.data.vertices)-sewing.size)))
 start(H)
 for sign,x in [(-1,.191),(1,3.109)]:
  box((x,3.132,.59),(.533,.505,.039),walnut)
  for k in [-1,1]:box((x+k*.251,3.132,.38),(.032,.505,.424),ebony)
  box((x,3.132,.19),(.519,.505,.048),walnut)
  box((x,3.134,.312),(.471,.481,.208),walnut)
  box((x,3.371,.312),(.471,.034,.187),ebony)
  box((x,3.128,.433),(.474,.488,.021),maple)
  box((x,2.946,.388),(.487,.04,.395),walnut)
  box((x,2.93,.354),(.381,.019,.126),walnut)
  box((x,2.951,.366),(.221,.021,.084),carbon)
  for x1 in [-.072,0,.072]:box((x+x1,2.97,.362),(.039,.012,.043),zinc)
  # curved bedside readers
  xx=1.65+1.205*sign
  box((xx,2.973,1.109),(.038,.115,.126),silver)
  box((xx,2.894,1.109),(.051,.049,.145),zinc)
  rod((xx,3.021,1.144),(xx,3.048,1.144),.0112,silver,22)
  rod((xx,3.031,1.084),(xx,3.034,1.084),.0085,carbon,20)
  box((x,3.384,.343),(.139,.017,.014),walnut)
 finish("146 / Cantilever bedsides",.003)
 start(H)
 for sign,x in [(-1,.199),(1,3.151)]:
  xx=1.65+1.205*sign
  p=spline([(xx,3.048,1.144),(xx,3.065,1.224),(xx-.018*sign,3.112,1.324),(xx-.074*sign,3.184,1.43),(xx-.149*sign,3.213,1.434),(xx-.175*sign,3.236,1.383)],8)
  pipe(p,.00572,silver)
  axis=V((-.031*sign,.022,-.089))
  for amount in (.111,.173,.235,.297,.359):
   rod(p[-1]+axis*amount,p[-1]+axis*(amount+.018),.0187+.0058*amount,steel,27)
  rod(p[-1],p[-1]+V((-.031*sign,.022,-.089)),.0172,silver,24,r2=.023)
  rod(p[-1]+V((-.031*sign,.022,-.089)),p[-1]+V((-.032*sign,.022,-.094)),.018,plaster,24)
  xx=1.65+sign*1.469
  box((xx,2.928,1.824),(.047,.118,.121),carbon)
  cyl((xx,2.997,1.828),.041,.199,carbon,40)
  for signz in (-1,1):
   z=1.828+.101*signz
   cyl((xx,2.997,z),.037,.005,emit,32)
   lathe((xx,2.997,z),[(.041,-.004),(.041,.004),(.038,.004),(.038,-.004),(.041,-.004)],carbon,44)
   o=lamp((xx,2.997,z+signz*.012),2.95,.032,H,(1,.673,.379),'SPOT')
   o.data.spot_size=1.065;o.data.spot_blend=.72
   o.rotation_euler=(H.to_3x3()@V((0,.18,-signz))).to_track_quat('Z','Y').to_euler()
 finish("146 / Reading arms & sconces")
bedding()

