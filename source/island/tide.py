"""Baa Atoll. Analytic colour attenuation over a continuous reef shelf.
The shelf fit is in local metres and is not survey bathymetry."""
part('pool_light')
def numeric_surface(title,B,x,y,z,m,colorbuffer=None):
 # Efficient native quads; no source maps needed after authoring.
 ny,nx=z.shape
 data=np.empty((ny,nx,3),dtype='f');data[:,:,0]=x;data[:,:,1]=y;data[:,:,2]=z
 me=bpy.data.meshes.new(title)
 me.vertices.add(ny*nx);me.vertices.foreach_set('co',data.ravel())
 rows=np.arange(ny*nx,dtype=np.int32).reshape(ny,nx)
 index=np.stack((rows[:-1,:-1],rows[:-1,1:],rows[1:,1:],rows[1:,:-1]),-1).ravel()
 me.loops.add(len(index));me.loops.foreach_set('vertex_index',index)
 me.polygons.add(len(index)//4);me.polygons.foreach_set('loop_start',np.arange(0,len(index),4,dtype=np.int32))
 me.polygons.foreach_set('use_smooth',np.ones(len(index)//4,dtype=np.bool_))
 me.materials.append(m)
 if colorbuffer is not None:
  attr=me.color_attributes.new('Seafloor','FLOAT_COLOR','POINT')
  attr.data.foreach_set('color',colorbuffer.astype('f').ravel())
 me.update(calc_edges=True)
 o=obj(title,me);o.matrix_world=B;return o
def layers(o):
 return o*.5+.5
def dist_contour(x,y,xy_list):
 dist=np.full(x.shape,800**2,dtype=np.float32)
 inside=np.zeros(x.shape,dtype=np.bool_)
 coords=[xy(*p) for p in xy_list]
 for (u,v),(w,t) in zip(coords,coords[1:]+coords[:1]):
  a=w-u;b=t-v
  f=np.clip(((x-u)*a+(y-v)*b)/(a*a+b*b+1e-7),0,1)
  d=(x-u-f*a)**2+(y-v-f*b)**2
  dist=np.minimum(dist,d)
  if abs(b)>.0001:
   inside^=((v>y)!=(t>y))&(x<u+a*(y-v)/b)
 return np.sqrt(dist)*np.where(inside,-1.,1.)
def values(x,y,scale,seed):
 # compact interpolated noise using 2d table, tile period well outside scene
 rng=np.random.default_rng(seed)
 g=rng.uniform(-1,1,(1024,1024)).astype(np.float32)
 g[:,-1]=g[:,0];g[-1,:]=g[0,:]
 a=x/scale;b=y/scale;u=np.floor(a);v=np.floor(b)
 fu=a-u;fv=b-v;fu=fu*fu*(3-2*fu);fv=fv*fv*(3-2*fv)
 i=u.astype(np.int32)%1023;j=v.astype(np.int32)%1023
 return (1-fv)*((1-fu)*g[j,i]+fu*g[j,i+1])+fv*((1-fu)*g[j+1,i]+fu*g[j+1,i+1])
def ss(a,b,t):
 t=np.clip((t-a)/(b-a),0,1);return t*t*(3.-2.*t)
def reef_geo():
 # Logarithmic skirt removes long transition triangles from the oblique aerial views.
 ex=np.geomspace(2.,1800.,24,dtype='f')
 x,y=np.meshgrid(np.r_[-12500,-540.-ex[::-1],np.linspace(-540,540,1433,dtype='f'),540.+ex,12500],np.r_[-12500,-365.-ex[::-1],np.linspace(-365,365,979,dtype='f'),365.+ex,12500])
 a=values(x,y,30.55,15);b=values(x,y,10.42,92);d=values(x,y,3.17,3);e=values(x,y,1.352,86)
 coast=[(270,258),(294,219),(335,179),(414,163),(539,174),(713,112),(755,113),(782,157),(782,208),(681,317),(650,361),(546,369),(404,369),(302,342),(284,296)]
 boundary=[(-27,300),(41,236),(157,211),(206,187),(300,137),(359,110),(455,81),(535,74),(604,72),(704,53),(841,-13),(911,-23),(958,-1),(962,42),(936,100),(901,170),(807,301),(735,382),(696,410),(616,414),(531,408),(404,409),(228,409),(137,424),(60,413),(7,385)]
 deep=dist_contour(x,y,boundary)+a*7.58+b*3.44+d*1.63+e*.861
 beach=dist_contour(x,y,coast)+a*4+b*1.74+d*.511
 # Logged reef line is a band seen from the 146 platform, not a land boundary.
 dx=x-xy(900,77)[0];dy=y-xy(900,77)[1]
 u=dx*cos(radians(EAST_ANGLE))+dy*sin(radians(EAST_ANGLE))
 v=-dx*sin(radians(EAST_ANGLE))+dy*cos(radians(EAST_ANGLE))
 reefedge=np.interp(u,[-118,-100,-82,-65,-43,-.12,52,91,127,173,226],[-7,29,51,64,68,68,66,61,54,47,31])+a*2.67+b*2.03+d*1.142
 reefedge+=9.24*ss(-75.,-6.,u)*(1.-ss(79.,149.,u))
 margin=ss(-53.,5.,v)*ss(-146,-86,u)*(1-ss(185,253,u))
 deep=deep*(1.-margin)+(v-reefedge-4)*margin
 # Raised reef rim is only shallow seaward of house rows. Lagoon floor falls moderately from the sand.
 slope=ss(-18,73,deep)
 shore=ss(-3,28,beach)
 patch=ss(-.44,.488,a*.67+.62*b+.72*d+.56*e)
 coral=np.minimum(.91,.714*ss(-46,-19,deep)+.76*ss(63,113,beach)+.54*patch)*shore
 rough=coral*ss(-.347,.431,b*.51+d*.746+e*.946)
 z=-.92-1.6*shore+rough*.66-.254*a-.157*e-slope*22.1
 z=np.minimum(z,-1.431);z=z*(1-ss(79.,110.,deep))-24.15*ss(79.,110.,deep)
 rgba=np.ones((*z.shape,4),dtype='f')
 shorecol=np.array([.63,.8,.671])
 color0=np.array([.036,.337,.306])
 color1=np.array([.0052,.061,.071])
 color2=np.array([.0013,.0094,.031])
 col=(1-shore[:,:,None])*shorecol+shore[:,:,None]*color0
 col=col*(1-rough[:,:,None]*.893)+color1*rough[:,:,None]*.893
 col*=((.759+.097*a+.128*b+.132*d+.081*e)[:,:,None])
 fade=ss(-12,36,deep)
 col=col*(1-fade[:,:,None])+fade[:,:,None]*np.array([.003,.102,.174])
 fade=np.maximum(ss(4,76,deep+.8*a),np.maximum(ss(194,245,abs(y)),ss(409,464,abs(x))))
 col=col*(1-fade[:,:,None])+fade[:,:,None]*color2
 # Foreground fore-reef. Alternating ribbons of sand, blue-green coral and rubble.
 shelf=ss(-7,5,v)*ss(-115.,-73.,u)*(1-ss(61.,149.,u))*(1-ss(-3,18,v-reefedge))
 slab0=np.clip(.53+.24*b+.285*d+.262*e+.083*a,0,1)
 mosaic=(np.array([.044,.301,.293])[None,None,:]*(1-slab0[:,:,None])+
         np.array([.010,.055,.064])[None,None,:]*slab0[:,:,None])*(1+.19*e+.147*d+.125*a)[:,:,None]
 # Shorter rubble tongues at the sheltered foot of the reef.
 detail0=values(x,y,1.702,175)
 fine0=values(x,y,1.102,33)
 shoals=np.clip(.57+.331*e+.126*d+.285*detail0+.297*fine0+.109*b,.0,1.)
 patches=(np.array([.039,.35,.301])[None,None,:]*(1-shoals[:,:,None])+np.array([.007,.047,.059])[None,None,:]*shoals[:,:,None])
 patches*=np.maximum(.222,1.03+.33*detail0-.24*e+.22*b+.407*fine0)[:,:,None]
 mosaic=.311*mosaic+.689*patches
 col=col*(1.-.875*shelf[:,:,None])+.875*mosaic*shelf[:,:,None]
 edge=np.maximum(ss(259.,336.,abs(y)),ss(449.,506.,abs(x)))
 z=z*(1.-edge)-edge*24.15
 rgba[:,:,:3]=col*(1.-edge[:,:,None])+edge[:,:,None]*color2
 rgba[:,:,3]=(1-ss(27,95,deep))*(1-edge)
 global reef_grid
 reef_grid=(x[0,:],y[:,0],z,deep,rough)
 numeric_surface('Coral shoal • bathymetry',N,x,y,z,reefmaterial(),rgba)
 farfloor=mat('Ocean / blue light extinction','082442',.69)
 start(N);grid([[(x,y,-36) for x in (-12200,12200)] for y in (-12200,12200)],farfloor);finish("Ocean • abyss")
def reefmaterial():
 m=mat('Coral sand • suspended light','99e4df',.812)
 att=node('Attribute',-960,347);att.attribute_name='Seafloor'
 co=node('TexCoord',-1230,-9)
 macro=node('TexNoise',-945,85,Scale=1.24,Detail=6.1,Distortion=.35,Roughness=.71)
 detail=node('TexNoise',-945,-179,Scale=6.22,Detail=4.6,Distortion=.43,Roughness=.645)
 for op in (macro,detail):link(co,op,0,'Object')
 mix=node('MixRGB',-261,270);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 link(att,mix,1)
 mapcurve(macro,mix,2,[(.272,(.081,.157,.155)),(.585,(1.21,1.16,1.114)),(.47,(.52,.64,.636))],-631,103)
 effect=node('MixRGB',-19,41);effect.blend_type='MULTIPLY';effect.inputs[0].default_value=.755
 link(mix,effect,1)
 mapcurve(detail,effect,2,[(.32,.316),(.631,1.446)],-599,-210)
 bp=node('Bump',-56,-276,Strength=.72,Distance=.172)
 link(macro,bp,'Height');link(bp,bs,'Normal')
 ncol=refracted_light(effect,co,2.386,.32,True)
 mixremote=node('MixRGB',82,415);mixremote.inputs[1].default_value=(.0013,.0094,.031,1)
 link(att,mixremote,0,'Alpha');link(ncol,mixremote,2);link(mixremote,bs,0)
 mapcurve(att,bp,'Strength',[(.019,.0),(.996,.72)],-826,542,'Alpha')
 return m
def liquid_surface(name,scales,deep,texture_speed=.54):
 m=mat(name,'fcfdff',.022,1.)
 gloss=node('BsdfAnisotropic',147,260,Color=(.296,.56,.842,1) if deep else (.827,.961,1.,1),Roughness=.034 if deep else .018)
 if deep:
  gloss.name='Reflecting sky'
  reach=node("CameraData",-1241,926)
  far=node('Math',-1019,961);far.operation='DIVIDE';far.inputs[1].default_value=751.;link(reach,far,0,'View Distance')
  mapcurve(far,gloss,'Roughness',[(.0,.033),(1.,.248),(.157,.062),(.39,.113),(.657,.191)],-711,945)
 out=next(i for i in nt.nodes if i.type=='OUTPUT_MATERIAL')
 co=node('TexCoord',-1627,0);prev=None
 for i,(scale,mag,asp) in enumerate(scales):
  v=node('VectorMath',-1380,-i*300);v.operation='MULTIPLY';v.inputs[1].default_value=(scale,scale*asp,scale*.256);link(co,v,0,'Object')
  mv=node('VectorMath',-1191,-i*300);mv.operation='ADD';link(v,mv,0)
  for t in [1,2400]:
   mv.inputs[1].default_value=(-.079*(t-1)/24*texture_speed*scale,.137*(t-1)/24*texture_speed*scale,.062*(t-1)/24*(1+i))
   mv.inputs[1].keyframe_insert("default_value",frame=t)
  n=node('TexNoise',-981,-i*300,Scale=1,Detail=2.1,Distortion=.186,Roughness=.471);link(mv,n,0)
  h=node('Bump',-751+i*179,-99-i*201,Strength=.85,Distance=mag);link(n,h,'Height')
  if prev:link(prev,h,'Normal')
  prev=h
 link(h,bs,'Normal')
 bs.inputs['Base Color'].default_value=(.351,.61,.952,1) if deep else (.779,.92,1.,1)
 bs.inputs['Roughness'].default_value=.019 if deep else .038
 refr=node('BsdfRefraction',-198,269,IOR=1.333,Roughness=.014 if deep else .01,Color=(.65,.962,.992,1) if deep else (.373,.91,.966,1))
 link(h,refr,'Normal')
 trans=node('BsdfTransparent',-159,556,Color=(.934,.983,1.,1))
 ray=node('LightPath',-618,675)
 surf=refr
 # explicit Fresnel term from water index. Reflection darkens on the open ocean.
 f=node('Fresnel',123,702,IOR=1.333);link(h,f,'Normal')
 film=node('MixShader',483,356);link(f,film,0);link(surf,film,1);link(gloss,film,2);link(h,gloss,'Normal')
 ss=node('MixShader',726,436);link(ray,ss,0,'Is Diffuse Ray');link(film,ss,1);link(trans,ss,2)
 # Shadow rays travel *from the substrate*. Testing them with the same Fresnel
 # as the camera would incorrectly extinguish sunlight near the critical angle.
 direct=node('MixShader',964,426);link(ray,direct,0,'Is Shadow Ray');link(ss,direct,1);link(trans,direct,2)
 out.location=(1172,379)
 link(direct,out,0)
 return m
def waves():
 sea=liquid_surface('Open lagoon • capillary waves',[(.241,.243,1.368),(.978,.097,1.917),(4.83,.0191,2.1),(18.67,.00307,1.749)],True)
 sea_motion(sea)
def atmosphere():
 global nt
 nt=s.world.node_tree
 a=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT')
 bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
 mapping=next(n for n in nt.nodes if n.type=='MAPPING')
 # The sky beneath the horizon is discarded by the water surface. Bring distant clouds just above that line.
 shift=node('VectorMath',-502,254);shift.operation='ADD';shift.inputs[1].default_value=(0,0,.035)
 link(mapping,shift,0);link(shift,a,0)
 tc=node('TexCoord',-1160,-440);sep=node('SeparateXYZ',-950,-411);link(tc,sep,0,'Generated')
 blend=node('MixRGB',-129,345);blend.blend_type='MULTIPLY';blend.inputs[0].default_value=1.;blend.inputs[2].default_value=(1.29,1.565,1.879,1)
 link(a,blend,1)
 # Clear equatorial azure scattered by the lower atmosphere.
 haze=node('MixRGB',54,331);haze.blend_type='ADD';haze.inputs[0].default_value=1.
 link(blend,haze,1)
 mapcurve(sep,haze,2,[(0.,(.119,.388,.901)),(.59,(.004,.087,.131))],-543,-366,2)
 ray=node('LightPath',-345,859)
 choose=node('MixRGB',263,615);link(ray,choose,0,'Is Camera Ray')
 # Integrate the diffuse sky only once. Remove the photographed disk from indirect
 # rays; the actual sun lamp is aligned with the disk and casts one set of shadows.
 diffuse=node('VectorMath',-85,737);diffuse.operation='MINIMUM'
 diffuse.inputs[1].default_value=(5.71,6.217,7.87)
 link(a,diffuse,0);link(diffuse,choose,1);link(haze,choose,2)
 link(choose,bg,0)
group("Tide  /  Indian Ocean")
remove('03',('Bomboras','Sea •'))
reef_geo()
part('swell')
waves()
atmosphere()

