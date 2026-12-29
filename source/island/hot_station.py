"""Spun steel on three burner rings. Local coordinates are in metres.
A cooking insert and every scallion use the very same inner radius table.
"""
from mathutils.bvhtree import BVHTree as KitchenBVH
hot_iron=mat("Wok / burnished blue iron","191b1e",.357,.82,"47403c",(36,44,46),.000082)
bs.inputs['Coat Weight'].default_value=.134
seasoned=mat("Wok / seasoned bowl","241d1b",.317,.692,"484039",(10,10,16),.00012)
bs.inputs['Coat Weight'].default_value=.261
bs.inputs['Coat Roughness'].default_value=.19
rolled=mat("Wok / chased rim","544c40",.289,.782,"82796f",(105,105,20),.000094)
panwood=mat("Wok / worn rosewood","2d130b",.405,0,"865435",(235,12,257),.000165)
hot_rivet=mat('Wok / dark rivet','514d47',.27,.87)
oildrop=mat("Wok / hot oil","341e11",.169,.04,"7e4d21",(105,195,77),.000079)
bs.inputs['Coat Weight'].default_value=.513
bs.inputs['IOR'].default_value=1.48
sizzle=[]
for title,low,hi in [
 ('Snow pea','224016','91b83a'),('Spring onion','3d681f','b1bf48'),
 ('Ginger','a26328','f3d592'),('Capsicum','801504','fc580e'),
 ('Red chilli','83130b','d63710'),('Garlic','b57838','efd598'),
 ('Lime leaf','1e3910','628b24'),('Caramelised edge','3d1f0e','ad6424'),
 ('Baby corn','b36b0e','e8c260'),('Shallot skin','7a2941','efc5bc')]:
 sizzle.append(mat('Market / '+title,low,.329,0,hi,(105,83,177),.00034))
 warm=node('MixRGB',-184,285); warm.blend_type='MULTIPLY'
 warm.inputs[2].default_value=(.22,.064,.018,1)
 damp=node('TexNoise',-760,433,Scale=108,Detail=6.2,Roughness=.683)
 link(tc,damp,0,'Object')
 mapcurve(damp,warm,0,[(.33,.04),(.698,1.),(.515,.215)],-493,434)
 link(bs.inputs[0].links[0].from_node,warm,1);link(warm,bs,0)
 mapcurve(damp,bs,'Roughness',[(.265,.219),(.62,.419)],-352,-503)
 bs.inputs['Coat Weight'].default_value=.376
 bs.inputs['Coat Roughness'].default_value=.169
# Cross-section of the inside of the wok, from bottom to rolled rim.
inside_pan=[(.0,1.025),(.029,1.026),(.055,1.029),(.079,1.034),(.108,1.043),
 (.131,1.053),(.151,1.0674),(.164,1.0786),(.182,1.0955),(.197,1.1145),
 (.21,1.134),(.221,1.1525),(.231,1.172),(.233,1.177)]
def steel_pan(x):
 C=T(x,-1.154)
 # The visible pan is continuous through the outer wall, turned rim and interior.
 outer=[(u+(.0045 if u>.015 else 0.),v-.0051) for u,v in inside_pan]
 lip=[(.2388,1.1775),(.238,1.1807),(.236,1.182),(.233,1.181),(.2321,1.179)]
 def shell(pr,m):
  lathe((0,0,0),pr,m,112,C)
 shell(outer,hot_iron)
 shell([outer[-1]]+lip+[inside_pan[-1]],rolled)
 shell(inside_pan[::-1],seasoned)
 # The short handle and neck terminate against saddles on the outside.
 for sg in (-1,1):
  for sign in (-1,1):
   x0=.045*sign
   row=[]
   for zz,rr in [(1.124,.2033),(1.13,.2074),(1.138,.2124),(1.144,.2159),(1.151,.2201),(1.159,.2243)]:
    rad=rr+.0115; y=sg*sqrt(rad*rad-x0*x0); v=V((x0/rad,y/rad,-.58)).normalized()
    row.append(C@V((x0,y,zz)))
   pipe(row,.0059,hot_rivet,n=16)
   rad=.21248;y=sg*sqrt(rad*rad-x0*x0)
   normal=V((x0/rad,y/rad,-.59)).normalized()
   pos=V((x0,y,1.138))
   rod(pos-normal*.0011,pos+normal*.0155,.00462,hot_rivet,16,C)
   rod(pos-normal*.0023,pos+normal*.0007,.0062,rolled,22,C,r2=.0064)
   # Small domed fastener on the inside; no tubes protrude through the bowl.
   rod(pos-normal*.0032,pos-normal*.00222,.0041,hot_rivet,20,C,r2=.0057)
 for sign in (-1,1):
  pipe([C@V((.045*sign,-.224,1.144)),C@V((.033*sign,-.25,1.151)),C@V((.011*sign,-.30,1.176))],.0088,hot_rivet,n=14)
 pipe([C@q for q in spline([(-.045,.224,1.146),(-.047,.248,1.159),(-.046,.288,1.18),(-.033,.297,1.185),(.031,.297,1.185),(.048,.288,1.18),(.047,.247,1.158),(.045,.224,1.146)],5)],.0095,rolled,n=18)
 a=V((0,-.281,1.167));b=V((.124,-.542,1.303));u=(b-a).normalized()
 neck=C@T(*a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
 rod(a,a+u*.099,.017,hot_rivet,32,C,.022)
 lathe((0,0,0),[(0,.078),(.022,.078),(.023,.082),(.023,.102),(.022,.105),(.0,.105)],rolled,40,neck)
 lathe((0,0,0),[(0,.101),(.022,.101),(.024,.105),(.026,.111),(.026,.135),(.022,.23),(.025,.274),(.026,.303),(.024,.309),(.017,.312),(0,.312)],panwood,48,neck)
 for z in (.118,.123,.284,.293):
  lathe((0,0,z),[(.0254,-.0008),(.0263,0),(.0254,.0008)],hot_rivet,36,neck)
 cyl((0,0,.313),.006,.002,rolled,24,neck)

def wok_food():
 # Set each solid down on the upper envelope of the pan and the food already in it.
 # A local BVH measures depth along the vertical. The ingredients are not a billboard.
 rr=random.Random(696381); rnd=rr.uniform
 def small_drop(B,p,dim,m,n=9):
  a,b,h=dim
  lathe(p,[(a*cos(t),h*sin(t)) for t in np.linspace(-pi/2,pi/2,7)],m,n,B,b/a)
 def piece(B,t,j):
  if t==1: # A diagonally sliced hollow scallion
   C=B@R(rnd(-1.14,1.14),'Y')
   r=rnd(.0028,.0044); h=rnd(.0025,.0062)
   rows=[]
   for f,z in [(.63,-.5),(.93,-.5),(1.,-.34),(1.,.41),(.92,.5),(.64,.5),(.63,-.5)]:
    rows.append([C@V((r*cos(a)*f,r*sin(a)*f*.82,z*h+.28*r*cos(a)*f))for a in np.arange(15)*tau/15])
   grid(rows[:5],sizzle[1],True,True)
   grid(rows[4:],sizzle[0 if j%3 else 5],True,True)
  elif t==6: # sweet basil and baby spinach
   span=rnd(.016,.026);wide=rnd(.006,.011)
   rows=[]
   for u in np.linspace(-1,1,18):
    w=wide*(1.-u*u)**.75*(1-.32*u)
    rows.append([B@V((span*u,v*w,.004*u*u-.002*(1-abs(v))+.00041*cos(v*4+u*13)))for v in (-1.,-.72,-.29,0,.31,.68,1.)])
   grid(rows,sizzle[6]);pipe([r[3] for r in rows],.00038,sizzle[1],n=5)
  elif t in (5,7): # garlic, toasted shallot, cracked pepper
   r=rnd(.0011,.0052) if t==5 else rnd(.00056,.00192)
   small_drop(B,(0,0,0),(1.28*r,.88*r,.51*r),sizzle[t])
  else:
   # Tapered, curved blanched vegetables, crosscut red chillies and seared ginger.
   span=rnd(.016,.032) if t not in (9,2,8) else rnd(.011,.023)
   w=rnd(.0028,.0056) if t!=0 else rnd(.0056,.0081)
   z=rnd(.0021,.0043) if t!=0 else .0023
   bend=rnd(-.006,.006)
   rows=[]
   for u in np.linspace(-1,1,18):
    r=(.5+.45*(1-u*u)**.35 if t not in (4,0) else .06+.86*(1-u*u)**.79)
    r*=1+.096*cos(4*u+j)+.082*sin(15*u+.3*j)
    row=[]
    for a in np.arange(12)*tau/12:
     yc=w*cos(a)
     ht=z*sin(a)*r+.0031*u*u+.00079*cos(8*u+j)+(.0023*(abs(yc)/w)**2 if t in (3,4,9) else .0)
     row.append(B@V((span*u+.00046*sin(a+j),yc*r+bend*(1-u*u),ht)))
    rows.append(row)
   grid(rows,sizzle[t],True,True,True)
   for k,rev in [(0,-1),(-1,1)]:add(rows[k],[tuple(range(12))[::rev]],sizzle[5 if t==8 else t])
   if t==0:
    for u in [-.49,-.17,.15,.47]:
     small_drop(B,(u*span,bend*(1-u*u),.00155+.0031*u*u+.00079*cos(8*u+j)),(.0036,.003,.0019),sizzle[1],10)
    pipe([row[0]for row in rows],.00036,sizzle[1],n=6)
   elif t in (3,4,9):
    pipe([row[10]for row in rows[2:-1]],.00036,sizzle[7 if j%3==0 else t],n=5)
 for station in (0,1,3):
  ox=4.215+station*.678;oy=-1.154
  # Use the final, faceted-steel surface as the collision proxy for the first layer.
  start(pass_frame)
  lathe((ox,oy,0),inside_pan,seasoned,112)
  base_bvh=KitchenBVH.FromPolygons(verts,faces)
  start(pass_frame)
  tops=[]
  j=0
  order=([0,3,1,3,2,8,4,1,9,5,2] if station==1 else [0,0,1,5,6,8,2,9] if station==0 else [1,2,3,4,8,8,9])
  n=524 if station==1 else 316 if station==0 else 248
  contacts=[]
  for j in range(n+132):
   u=rr.random()
   a=j*2.399963+rr.random()*.233
   if j<n:
    t=rr.choice(order) if j<n-16 else (6 if j%3 else 1)
    r=(.144 if j<n*.71 else .115 if j<n-20 else .08)*sqrt(u)
   else:
    t=7 if j%4 else 1
    r=.143*sqrt(u)
   angle=a+rnd(-1.89,1.89)
   x=ox+r*cos(a);y=oy+r*sin(a)
   B=T(x,y,0,angle)@R(.19*cos(angle-a)*r/.105+rnd(-.14,.14),'Y')@R(rnd(-.38,.38))
   off=len(verts);first=len(faces)
   piece(B,t,j)
   v=np.asarray(verts[off:],dtype='f');lo=v.min(0);hi=v.max(0)
   nearby=[b for u0,u1,v0,v1,b in tops if u0<=hi[0] and u1>=lo[0] and v0<=hi[1] and v1>=lo[1]]
   # Settle until a point on the underside touches the previous layer.
   floor=-1.
   for px,py,pz in v:
    p=(px,py,1.40)
    support=base_bvh.ray_cast(p,(0.,0.,-1.))[0].z
    for tree in nearby:
     pt=tree.ray_cast(p,(0.,0.,-1.))[0]
     if pt is not None:support=max(support,pt.z)
    floor=max(floor,support-pz)
   if floor+hi[2]>1.158:
    del verts[off:];del faces[first:];del smooth[first:];del ids[first:]
    continue
   v[:,2]+=floor+.00001
   verts[off:]=v.tolist()
   tris=[tuple(i-off for i in poly)for poly in faces[first:]]
   tops.append((lo[0],hi[0],lo[1],hi[1],KitchenBVH.FromPolygons(v,tris)))
   contacts.append([off,len(v)])
  food=finish(('Hawker / Peppers and greens' if station==1 else 'Hawker / Aromatics '+str(station)))
  food['Portions']=len(contacts)
  food['Piece starts']=[a[0]for a in contacts]
  food['Pan centre x']=ox
  print('Stir fry',station,len(contacts),len(verts),flush=True)
  start(pass_frame)
  for j in range(142):
   a=rnd(0,tau);r=rnd(.134,.228)
   z=np.interp(r,[q[0]for q in inside_pan],[q[1]for q in inside_pan])
   slope=np.interp(r,[.13,.154,.188,.22,.232],[.46,.63,.84,1.09,1.1])
   C=T(ox+r*cos(a),oy+r*sin(a),z+.00004,a)@R(-slope,'Y')
   u=rnd(.00029,.00105)
   small_drop(C,(0,0,0),(u*1.1,u*.83,.31*u),oildrop if j%7 else sizzle[7],7)
  finish("Hawker / Tempura oil "+str(station))
