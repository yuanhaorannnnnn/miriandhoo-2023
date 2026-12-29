"""Metre-based solid projection, light response and selected packed PBR data."""
def mapcurve(feed,out,chan,points,x=-254,y=46,channel=0):
    cr=node("ValToRGB",x,y);cr.color_ramp.interpolation='EASE'
    e=cr.color_ramp.elements
    for i,(loc,c) in enumerate(points):
        a=e[i] if i<2 else e.new(loc)
        a.position=loc;a.color=color(c) if isinstance(c,(str,list,tuple)) else (c,c,c,1)
    link(feed,cr,0,channel);link(cr,out,chan)
    return cr
images={}
def texture(asset,kind,vector,x=-681,y=0):
 file=asset+'_'+kind+'.jpg'
 if file not in images:
  im=bpy.data.images.load(str(base/'assets'/file))
  if kind!='diff':im.colorspace_settings.name="Non-Color"
  im.pack();im.filepath_raw='//'+file;images[file]=im
 o=node('TexImage',x,y);o.image=images[file];o.interpolation='Linear'
 link(vector,o,0);return o
def vector_map(u,v,phase=(0,0),source='Object'):
    tc=node('TexCoord',-1630,0)
    dots=[]
    for i,row in enumerate([u,v]):
        o=node('VectorMath',-1380,180-i*260);o.operation='DOT_PRODUCT'
        link(tc,o,0,source);o.inputs[1].default_value=row;dots.append(o)
    combine=node('CombineXYZ',-1190,0)
    for i,dot in enumerate(dots):link(dot,combine,i,'Value')
    add=node('VectorMath',-990,0);add.operation='ADD'
    link(combine,add,0);add.inputs[1].default_value=(*phase,0)
    return add
def measured(name,asset,across,length,c0,c1,rough=.45,depth=.00036,phase=(0,0),seal=.0):
 # Local across and length vectors in reciprocal metres. Raw maps projected onto engineered panels.
 m=mat(name,c0,rough)
 along=asset in ('wood_table_001','brown_planks_03')
 uv=vector_map(across if along else length,length if along else across,phase)
 im=texture(asset,'diff',uv,-690,190)
 gray=node('RGBToBW',-455,224);link(im,gray,0)
 lo,hi={'wood_table_001':(.002,.043),'wood_floor_deck':(.012,.159),'white_marble':(.201,.722),'brown_planks_03':(.026,.244),'plywood':(.027,.248),'coast_sand_01':(.052,.344)}[asset]
 mapcurve(gray,bs,0,[(lo,c0),(hi,c1)],-226,221)
 r=texture(asset,'rough',uv,-670,-100)
 center={'wood_table_001':.24,'white_marble':.082,'brown_planks_03':.74,'plywood':.75,'wood_floor_deck':.425,'coast_sand_01':.956}[asset]
 mapcurve(r,bs,'Roughness',[(center-.28,rough-.13),(min(.999,center+.28),min(.992,rough+.13))],-240,-85)
 if asset=='white_marble':return m
 h=texture(asset,'nor_gl',uv,-670,-378)
 # The textures are tangent-space normals. Use both derivatives of the
 # measured projection instead of treating a colour channel as a height field.
 sep=node('SeparateXYZ',-453,-682);link(h,sep,0)
 normal=node('NewGeometry',-1035,-974)
 accum=node('VectorTransform',-846,-972);accum.vector_type='NORMAL';accum.convert_from='WORLD';accum.convert_to='OBJECT'
 link(normal,accum,0,'Normal')
 force=min(.993,.486+.483*min(depth/.001,1.))
 for j,v in enumerate([across,length] if along else [length,across]):
    val=node('Math',-674,-905-j*281);val.operation='MULTIPLY_ADD'
    val.inputs[1].default_value=force*2.;val.inputs[2].default_value=-force
    link(sep,val,0,j)
    deriv=node('VectorMath',-423,-944-j*283);deriv.operation='SCALE'
    deriv.inputs[0].default_value=V(v).normalized()
    link(val,deriv,'Scale')
    term=node('VectorMath',-187+j*182,-955);term.operation='ADD';link(accum,term,0);link(deriv,term,1)
    accum=term
 norm=node('VectorTransform',222,-991);norm.vector_type='NORMAL';norm.convert_from='OBJECT';norm.convert_to='WORLD'
 link(accum,norm,0);link(norm,bs,'Normal')
 if seal:bs.inputs['Coat Weight'].default_value=seal;bs.inputs['Coat Roughness'].default_value=.269
 return m
def spun(name,basec,white,scale,rough=.65):
 m=mat(name,basec,rough,0,white,(scale,scale*.7,scale*.6),.000143)
 bs.inputs['Sheen Weight'].default_value=.22
 bs.inputs['Sheen Roughness'].default_value=.63
 return m
def sheer():
 m=spun('Muslin • ivory','eee9e4','fdfbf6',387)
 trans=node("BsdfTranslucent",120,283,Color=color("fff9f1"));mix=node("MixShader",484,206)
 mix.inputs[0].default_value=.314
 link(bs,mix,1);link(trans,mix,2);link(mix,next(o for o in nt.nodes if o.type=='OUTPUT_MATERIAL'),0)
 return m
oak=measured("Headboard • quartercut oak",'plywood',(.84,.583,.007),(.03,.01,.765),'673f29','c08e66',.41,.00034,(.19,.3),.12)
oaklight=measured("Sapele • dressed",'wood_table_001',(1.43,.574,.002),(.058,.021,.335),'83513b','b18463',.395,.00051,(.697,.15),.13)
maple=measured("Teak • radial",'plywood',(0,1.24,.7),(.648,.0,.0),'824125','c77244',.384,.00039,(.4,0),.13)
walnut=measured("Black ash • sawn edge",'wood_table_001',(.0,1.67,1.492),(.477,.0,.0),'211413','48291b',.35,.00048,(.434,0),.18)
ebony=measured("Wengé • cabinet",'wood_table_001',(.91,.0,.87),(.011,.51,.012),'170f0c','3c2b21',.336,.00056,(.189,.337),.16)
carbon=mat("Black anodised",'18181a',.285,.54)
umber=mat('Recessed substrate','261714',.59)
plaster=mat('Chalk • satin','e9e4dd',.66,0,'faf9f4',(43,44,47),.00061)
zinc=mat('Satin aluminium','d8d2cc',.28,.74)
silver=mat('Chrome • bath','e2e3e3',.137,.946)
gold=mat('Champagne • polished','c5a078',.235,.77)
milk=mat('Vitreous porcelain','efeee8',.152)
enamel=mat('Enamel • white','faf9f3',.208)
emit=mat('Lamp • 2850K','ffcc88',.216,0,emit=7.2)
cove=mat('Indirect white','ffdfac',.38,0,emit=3.36)
satin=spun('Cotton • oxford','eaedef','fffefd',555,.56)
down=spun('Sateen • ticking','eeedf2','fcfdff',451,.578)
dove=spun('Coverlet • fold','f3f1f0','fffeff',374,.515)
piping=spun('Piping • bronze grey','534533','9a8870',205,.54)
snow=spun('French hem • pale','f5f6f9','ffffff',351)
drape=sheer()
drape2=spun('Blackout linen','bdb4a9','e1dacf',111)
flax=spun('Natural linen • daybed','cbbfa8','f1e6d5',260,.76)
textile=spun('Wool • ocean','2b6479','76a3b8',287)
sofa=spun('Ecru • twill','ccc6b4','f7f3e8',246)
window=glassmat("Tempered • neutral tint","efefef",.028,1.482,(.975,.987,.99))
shade=mat('Screen • off','08080b',.163,.136)
mirror=oldmat('Silvered')
steel=oldmat('Brushed')
jade=oldmat("Celadon")
stone=oldmat('Travertine')
floorboards=[measured("Merbau • strip "+str(i),'wood_table_001',(.0,.721,.25),(.432,.004,0),a,b,.338+i*.007,.00029,(i*.113,-i*.341),.192) for i,(a,b) in enumerate([("8c5030","c5865a"),("935636","cb8958"),("895438","bc7955"),("835033","bc7451"),("905635","bf794d")])]
# Lighting is shared across all views
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.056
sun=bpy.data.objects['Sun']
sun.data.energy=3.773
sun.data.color=(1,.941,.885)
sun.data.angle=.018
sun.rotation_euler=V((.117,-1.72,1.811)).to_track_quat('Z','Y').to_euler()
for n in s.world.node_tree.nodes:
 if n.type=='BACKGROUND':n.inputs['Strength'].default_value=.816
 if n.type=='MAPPING':n.inputs['Rotation'].default_value[2]=1.23
def softbox(X,p,q,axis1,axis2,power,c=(.975,.988,1)):
 v=lamp(p,power,axis1,X,c,'AREA');v.data.shape='RECTANGLE';v.data.size_y=axis2
 v.rotation_euler=(X@V(q)-X@V(p)).to_track_quat('-Z','Y').to_euler();v.visible_glossy=False
 return v

