"""Continuous boardwalks; low rails and boat-shaped screens observed in the 2023–24 visitor view."""
part('layout')
def relative_copy(o,B,c,name,bevel=False):
 it=obj(name,o.data,c);it.matrix_world=B
 if bevel:
  for mo in o.modifiers:
   if mo.type=='BEVEL':
    b=it.modifiers.new('Edge','BEVEL');b.width=mo.width;b.segments=2;b.limit_method='ANGLE';b.angle_limit=mo.angle_limit
 return it
def timbers():
 # two tones of silvered, salt-washed timber
 m=[measured("Ironwood • wet edges "+str(i),"wood_table_001",(.718,1.421,.147),(.419,-.171,.22),a,b,.549,.001421,(i*.374,i*.186)) for i,(a,b) in enumerate([('504236','907555'),('715e51','b7a28c'),('816851','b89c85'),('7d654c','ada18d'),('533f31','978577')])]
 return m
pierboards=timbers()
railmat=measured("Ulin • silvered rail","plywood",(.825,.283,.595),(.238,.325,.364),"55483e","a79b88",.61,.00087,(.32,.153))
goose=mat("Safety • honey edge","946131",.443,0,"d0a15e",(11.4,2,4),.0012)
saltgrey=mat("Saline mineral bloom","c5bdb4",.74)
gates=[]
rail_guides=[]
remove("04",("Ulin",))
# Reuse the same non-interior shell only after the deck assembly test. Each end keeps its orientation.
def rebuild_offsets():
    east=[]
    west=[]
    for p,a in zip(E[1:],angles[1:]):
        h=p+unit(a)*2.8+unit(a+pi/2)*4.59
        east.append(N@T(*h,Z,a))
    for i in west_gates:
        p=W[i]
        d=(W[i+2]-W[i-2]).normalized()
        a=atan2(d.y,d.x)+pi
        h=p+unit(a)*2.8+unit(a+pi/2)*4.59
        west.append(N@T(*h,Z,a))
    return [east,west]
water_transforms=rebuild_offsets()
for tag in ['06','07']:
 col=oldgroup(tag)

 remove(tag)
group('Seaward  /  Repeating bays')
back(I,False)
standard_back=list(coll.objects)[0]
parts=[o for o in oldgroup('02').objects if o.name.startswith("146 / Deck")] or [o for o in s.objects if o.name.startswith(('146 / Deck','146 / Daylight','146 / Infinity','146 / Swim ladder','146 / Double-shell','146 / Ripple'))]
assert len(parts)==6, [o.name for o in parts]
for idx,arr in enumerate(water_transforms):
 c=oldgroup("07" if idx else "06")
 for i,B in enumerate(arr):
  number=("W%02d"%(i+1)) if idx else 145-i
  relative_copy(standard_back,B,c,str(number)+' / Curved screen')
  for o in parts:relative_copy(o,B,c,str(number)+o.name[3:])
  g=N.inverted()@B@V((-2.8,-4.59,0));p=N.inverted()@B@V((-2.8,0,0))
  gates.append((V(g[:2]),V(p[:2]),number,idx))
  # Engraved brass and a tiller handle.
  start(B)
  box((-3.913,1.137,1.536),(.591,.069,.284),walnut)
  box((-2.379,1.296,1.077),(.238,.073,.024),zinc)
  finish(str(number)+' / Latch')
  if idx:continue
  font=bpy.data.curves.new(str(number),'FONT');font.body=str(number);font.size=.199;font.align_x='CENTER';font.align_y='CENTER';font.materials.append(gold);font.extrude=.005
  o=obj(str(number)+' / Plate',font);o.matrix_world=B@T(-3.914,1.093,1.54)@R(pi/2)
rm(standard_back)
gates.append((E[0],E[0]+4.6*unit(angles[0]+pi/2),146,0))
def gate_test(p,seq,reach):
 return min((p-q).length for q in seq)<reach if seq else False
def boardwalk(pts,w,breaks,rail=True,ties=True,boards=True,step=.169,z=2.2,dense=False,trim=None):
 length=arclen(pts);L=length[-1]
 def sample(u):return interp(pts,length,max(0,min(u,L)))
 def cv(u):
  p=sample(u);q=(sample(u+.341)-sample(u-.341)).normalized()
  return T(p.x,p.y,z,atan2(q.y,q.x))
 start(N)
 runs=[];postset=set()
 n=round(L/step);ds=L/n
 for i in range(n):
  t=ds*(i+.5);B=cv(t)
  if boards:
   C=B@T(0,0,U(-.0011,.0011))
   pick(pierboards)  # keep the construction stream stable
   run_board(runs,(0,0,-.052),(ds-.007,w,.103),dockwood,C)
   if dense:
    for k in [-1,1]:
     for d in [-.043,.043]:
      screw(C,d,k*(w*.5-.199),.0007,.0065,umber)
    for k in (-1,1):
     screw(C,.046,k*.349,.0009,.0068,walnut)
     screw(C,-.046,k*.349,.0009,.0066,walnut)
  if i%19==1 and ties:
   for k in (-1,1):cyl((0,k*(w*.5-.163),-2.683),.104,5.081,ironbark,12,B)
   box((0,0,-.267),(.198,w-.072,.184),ironbark,B)
 for side in [-1,1]:
  y=side*(w/2-.035)
  m=ceil(L/1.017)
  for i in range(m):
   a=i*L/m;b=(i+1)*L/m;B=cv((a+b)*.5)
   p=cv(a)@V((0,y,.302));q=cv(b)@V((0,y,.302))
   if boards and side==1:box((0,0,-.181),(b-a+.149,w,.142),ironbark,B)
   if gate_test(sample((a+b)*.5),breaks.get(side,[]),1.341):continue
   if trim:
    mid=(a+b)*.5; gap=trim.get(side)
    if gap:
     if a<gap[0]<b:b=gap[0]
     elif a<gap[1]<b:a=gap[1]
     elif gap[0]<=mid<=gap[1]:continue
     p=cv(a)@V((0,y,.302));q=cv(b)@V((0,y,.302))
   if rail:
    timber_rail(runs,p,q,.075,.053,saltedrail)
    if dense:rail_guides.append((p.copy(),q.copy()))
    timber_rail(runs,p-V((0,0,.266)),q-V((0,0,.266)),.096,.058,kickboard)
    for pt in [p,q]:
     ptkey=(round(pt.x,3),round(pt.y,3))
     if ptkey not in postset:
      postset.add(ptkey)
      post(runs,pt,atan2(q.y-p.y,q.x-p.x))
   else:beam(p-V((0,0,.275)),q-V((0,0,.275)),.058,.061,pierboards[0])
 grain_coordinates(finish('Jetty / Footboards • edge & piles',.0018 if dense and L<8 else 0),runs)
def circular(C,r,angs):
 start(N)
 B=T(*C,Z)
 for i in range(36):
  v=(-.975+i*.05556)*r;b=sqrt(max(.01,r*r-v*v))
  box((0,v,-.052),(b*2,r*.05556-.004,.113),pick(pierboards),B)
 for t in np.arange(10)*tau/10:cyl(((r-.491)*cos(t),(r-.491)*sin(t),-2.571),.112,4.921,ironbark,10,B)
 for k in [-.391,-.247,-.098]:lathe((0,0,k),[(r-.23,0),(r,.0),(r,.114),(r-.056,.114)],railmat,72,B)
 for a,b in angs:
  pts=[(r*.988*cos(t),r*.988*sin(t),.314) for t in np.linspace(a,b,26)]
  pipe(pts,.0335,railmat,B,11)
  for t in np.linspace(a,b,9):
   cyl((r*.988*cos(t),r*.988*sin(t),.157),.024,.311,railmat,12,B)
 finish('Jetty / Turning head',.003)
group('Jetty  /  Sunrise and Sunset')
j1=E[0]-unit(angles[0])*4.291
j2=E[-1]+unit(angles[-1])*8.483
arc=spline([j1]+E+[j2],8)
arc_L=arclen(arc)
join_L=arc_L[80]+.046*(arc_L[88]-arc_L[80])
tangent=(E[10]-E[9]).normalized();crossing=(spine[0]-landing).normalized()
ct=tangent.dot(crossing);sn=abs(tangent.x*crossing.y-tangent.y*crossing.x)
start_left=(1.4185+1.491*ct)/sn;start_right=(1.4185-1.491*ct)/sn
left_cut=join_L+(1.4185*ct-1.491)/sn;right_cut=join_L+(1.4185*ct+1.491)/sn
boardwalk(arc,2.907,{1:[v[0] for v in gates if v[3]==0]},dense=True,trim={-1:(left_cut-.09,right_cut+.09)})
boardwalk([landing,spine[0]],3.052,{},dense=True,trim={1:(-1,start_left+.062),-1:(-1,start_right+.062)},z=Z-.005)
boardwalk(W,2.907,{-1:[v[0] for v in gates if v[3]==1]+[berth],1:[W[63],W[136]]},dense=True)
for ca,cb,num,i in gates:
 axis=(cb-ca).normalized()
 boardwalk([ca+axis*1.432,cb+axis*.038],1.876,{1:[cb],-1:[cb]},dense=num==146)
circular(j1,2.706,[(angles[0]+.76,angles[0]+tau-.76)])
circular(j2,2.273,[(angles[-1]+pi+.861,angles[-1]+3*pi-.861)])
# duplicate boards at the junction sit flush below the circular junction.
start(N)
B=T(*landing,Z,atan2(tangent.y,tangent.x))
for i in range(-13,14):
 x=i*.169
 y=sqrt(max(.003,2.242**2-x**2))
 box((x,0,-.033),(.164,2*y,.084),pick(pierboards),B)
finish('Jetty / Connection')
still("45 146 and Spa",H,(-4.7,-5.196,1.561),(3.478,-5.638,1.42),29)
still("46 Stroll",N,(*E[6],3.791),(*E[9],3.641),35)
still("47 Back along the boardwalk",N,(*E[10],3.82),(*E[7],3.71),37)
still("48 Coral",N,(*(E[10]+V((32,-56))),12.61),(*E[10],3.26),27)


# Steps and turns built on the fitted landings.
for j,p in enumerate([spine[0],W[0],W[-1]]):
 start(N)
 for h,r in enumerate([2.9,2.52,2.16]):
  z=1.864+.128*h
  cyl((*p,z),r,.14,pierboards[h+1],74)
  lathe((*p,z),[(r-.16,.034),(r+.009,.038),(r+.012,.064),(r-.048,.068)],railmat,81)
 finish("Jetty / Landing steps",.002)
for pt,idx in [(W[63],63),(W[136],136)]:
 t=(W[idx+2]-W[idx-2]).normalized()
 across=V((-t.y,t.x))
 pos=pt+across*3.173
 B=N@T(*pos,Z,atan2(t.y,t.x))
 start(B)
 cyl((0,0,-.127),2.935,.258,pierboards[1],58)
 for y in (-1,1):
  for x in (-1,1):cyl((x*1.657,y*1.597,-2.67),.178,4.991,ironbark)
 for x in [-1.264,1.264]:
  for y in [-.512,1.437]:box((x,y,1.24),(.091,.091,2.46),walnut)
 for x in np.arange(-1.697,1.697,.142):
  box((x,.491,2.399+.278*cos(x*.878)),(.141,2.741,.119),oldmat('Shingles •'))
 box((0,.861,.477),(2.394,.7,.159),oak)
 for k in (-1,1):box((k*1.121,.835,.199),(.218,.425,.428),walnut)
 finish('Jetty / Midpoint shelter')

