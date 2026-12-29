"""Cut each run of wood from one scanned board across its true width.
UVs and sun / wear weights stay in the native mesh even on curved bridges.
"""
mill=random.Random(6713)
def timber(title,b0,b1,rough0,bleach):
    m=mat(title,b0,rough0)
    uv=node("UVMap",-1624,-184);uv.uv_map="Saw cut"
    albedo=texture("brown_planks_03","diff",uv,-1366,638)
    gray=node("RGBToBW",-1119,569);link(albedo,gray,0)
    colour=node("MixRGB",-494,341);colour.blend_type='MULTIPLY'
    mapcurve(gray,colour,1,[(.024,b0),(.308,b1),(.124,tuple((x*.447+y*.553) for x,y in zip(color(b0)[:3],color(b1)[:3])))],-934,630)
    grade=node("Attribute",-1286,169);grade.attribute_name="Weather"
    separate=node("SeparateXYZ",-1096,179);link(grade,separate,0,"Vector")
    tint=node("ValToRGB",-845,331);tint.color_ramp.interpolation='LINEAR'
    el=tint.color_ramp.elements
    el[0].color=(.681,.611,.569,1.);el[1].color=(1.217,1.251,1.313,1.)
    link(separate,tint,0,2);link(tint,colour,2)
    colour.inputs[0].default_value=.56
    tc=node('TexCoord',-1403,-142)
    wind=node("TexNoise",-1107,-131,Scale=1.416,Detail=4.33,Roughness=.612)
    link(tc,wind,0,'Object')
    band=node('Math',-838,-197);band.operation="SUBTRACT";link(separate,band,0,1)
    band.inputs[1].default_value=.5
    d=node("Math",-614,-217);d.operation="ABSOLUTE";link(band,d,0)
    mask=node('Math',-385,-158);mask.operation="MULTIPLY";link(wind,mask,1)
    mapcurve(d,mask,0,[(.011,.386),(.498,.054),(.239,.218)],-673,64)
    silvery=node('MixRGB',-115,224);link(mask,silvery,0);link(colour,silvery,1)
    silvery.inputs[2].default_value=color(bleach)
    if title.startswith('146 /'):
        # Long torn fibres and dark joints in the grey, salt-worn boards. Per-board UVs.
        ve=node('VectorMath',-742,963);ve.operation='MULTIPLY';ve.inputs[1].default_value=(278.,8.61,3.);link(uv,ve,0)
        split=node('TexNoise',-526,983,Scale=1.,Detail=5.71,Roughness=.65,Distortion=.322);link(ve,split,0)
        glint=node('MixRGB',46,574);glint.blend_type='MULTIPLY';glint.inputs[0].default_value=.863
        link(silvery,glint,1);mapcurve(split,glint,2,[(.29,(.14,.105,.081)),(.679,(1.37,1.399,1.458)),(.43,(.639,.621,.574)),(.539,(1.05,1.06,1.073))],-288,982)
        link(glint,bs,0)
    else:link(silvery,bs,0)
    spec=texture("brown_planks_03","rough",uv,-1086,-602)
    mapcurve(spec,bs,'Roughness',[(.288,rough0-.125),(.961,rough0+.131)],-531,-592)
    n=texture("brown_planks_03","nor_gl",uv,-1112,-926)
    h=node('NormalMap',-584,-963,Strength=.621);h.uv_map='Saw cut';h.space='TANGENT'
    link(n,h,"Color")
    fibres=node("TexNoise",-826,-1337,Scale=227.,Detail=3.761,Roughness=.671)
    link(tc,fibres,0,"Object")
    bp=node("Bump",-217,-811,Strength=.167,Distance=.00015)
    link(fibres,bp,"Height");link(h,bp,"Normal");link(bp,bs,"Normal")
    if title.startswith('146 /'):
        wear=node('Bump',139,-1098,Strength=.51,Distance=.0024)
        link(split,wear,'Height');link(bp,wear,'Normal');link(wear,bs,'Normal')
    return m
dockwood=timber("Ulin / foot-polished grey","654d38","b7a390",.562,"cdbb9f")
roomdeck=timber("146 / salt-washed teak","5c473b","d8d1c5",.589,"cfc6b8")
woodsum=(3,251,495,716,939,1146,1357,1587,1808,2047)
def run_board(acc,p,size,wood,B=I,x_along=False):
    width,length,h=size if not x_along else (size[1],size[0],size[2])
    r=min(.0026,width*.083)
    l=length*.5;u=width*.5;v=h*.5
    profile=[(-u,-v),(u,-v),(u,v-r),(u-r*.29,v-r*.286),(u-r,v),(-u+r,v),(-u+r*.29,v-r*.286),(-u,v-r)]
    C=B@T(*p,-pi/2 if x_along else .0)
    n=mill.randrange(len(woodsum)-1);a,b=(woodsum[n]+8)/2048,(woodsum[n+1]-8)/2048
    flip=mill.random()<.51
    if flip:a,b=b,a
    offset=mill.uniform(0.,1.)
    stretch=mill.uniform(.413,.543)*(-1 if mill.random()<.5 else 1)
    shade=mill.uniform(.196,.873)
    idx=len(verts)
    pts=[];uv=[];shadeval=[]
    for side in (-1,1):
        for x,z in profile:
            pts.append(C@V((x,side*l,z)))
            t=(x/u+1)*.5
            uv.append((a+(b-a)*t,offset+side*l*stretch))
            shadeval.append((t,(side+1)*.5,shade))
    # XZ cross-section winding. Top surface runs across -X then towards -Y.
    faces0=[tuple(range(8)),tuple(range(15,7,-1))]
    for i in range(8):faces0.append((i,8+i,8+(i+1)%8,(i+1)%8))
    add(pts,faces0,wood,False)
    acc.append((idx,uv,shadeval))
def grain_coordinates(obj,segments):
    mesh=obj.data
    coords=np.zeros((len(mesh.vertices),2),dtype='f')
    weights=np.zeros((len(mesh.vertices),3),dtype='f')
    for start0,uvs,data in segments:
        coords[start0:start0+16]=uvs
        weights[start0:start0+16]=data
    uv=mesh.uv_layers.new(name="Saw cut")
    vert=np.empty(len(mesh.loops),dtype='i')
    mesh.loops.foreach_get("vertex_index",vert)
    uv.data.foreach_set("uv",coords[vert].ravel())
    param=mesh.attributes.new("Weather",'FLOAT_VECTOR','POINT')
    param.data.foreach_set("vector",weights.ravel())
    mesh.update()


saltedrail=timber("Handrail / sun-bleached ulin","493822","967d60",.561,"c0b299")
kickboard=timber("Kick board / honeyed sealer","693c19","bf935f",.552,"cdaf87")
ironstud=mat("Fixing / patinated stainless","514642",.476,.748,'aa9c87',(24,21,27),.00018)
socket=mat("Fixing / recess","231911",.761)
def timber_rail(acc,p,q,width,h,m):
    u=q-p
    if u.length<.003: return
    B=T(*((p+q)/2.),atan2(u.y,u.x)-pi/2)
    run_board(acc,(.0,.0,.0),(width,u.length-.0017,h),m,B)
def post(acc,p,rot):
    B=T(*p,rot)@R(pi/2)
    run_board(acc,(.0,-.216,.0),(.041,.431,.042),saltedrail,B)
    C=T(*p,rot)
    lathe((.0,.0,.0264),[(.01,-.0001),(.0101,.0013),(.0072,.002),(.0066,.001)],zinc,11,C)
    lathe((.0,.0,.028),[(.0066,.0),(.0066,.002),(.0042,.003),(.0,.0031)],ironstud,6,C)
    box((.0,.0,.0312),(.0072,.001,.00027),socket,C)
def screw(B,x,y,z,r,surround):
    # A small burnished centre, metal rim and recess. Local cap follows the
    # worn plank, including the physical gaps between adjacent boards.
    P=B@T(x,y,z)
    rows=[]
    for R0,h in [(1.097,-.0013),(1.,-.00021),(.723,-.00027),(.616,.00008)]:
        rows.append([P@V((r*R0*cos(t*tau/8),r*R0*sin(t*tau/8),h)) for t in range(8)])
    grid(rows[:3],surround,True,True)
    grid(rows[2:],ironstud,True,True)
    add(rows[3],[tuple(range(8))],ironstud)
    a=mill.uniform(0,tau)
    c0=P@T(a=a)
    add([c0@V((x,y,.000152)) for x,y in [(-.00281,-.00048),(.00281,-.00048),(.00281,.00048),(-.00281,.00048)]],[(0,1,2,3)],socket)

