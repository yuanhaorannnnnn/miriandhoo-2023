"""Screen on the bridge. Curved dark ribs with timber crosspieces, stucco
shadow behind them and moved handles for the closed doors. Longitudinal grain
and salt follow each real member. Only 146 needs a functioning interior."""
import bmesh
if 'orient_boards' not in globals():part('orient')
if 'point_at' not in globals():part('stations')
use('V  /  The shaded side of the villas')
def board_colour(label,colo,dust):
    gmat=basic(label,colo[1]);p=bsdf(gmat);g=Net(gmat,-2141,245,6)
    wood=next(im for im in D.images if im.name.startswith('wood_planks_grey_diff'))
    r=g.new('ObjectInfo').outputs['Random']
    uv=g.va(g.attr('Grain axis','Vector'),g.vs((.917,2.12,.149),r))
    co=g.tc()
    img=g.tex(wood,uv)
    grooved=g.vd(img,(.29,.614,.096))
    washes=g.noise(g.vx(co,(4.,4.,1.611)),1.,6.38,.618,.346,w=r)
    fine=g.noise(g.vx(uv,(184.5,7.461,1.7)),1.,4.746,.569,.431)
    grit=g.noise(g.vx(uv,(721,38.,4.)),1.,3.261,.577,.151)
    pigment=g.add(g.mul(g.map(grooved,.018,.235),.226),g.add(g.mul(fine,.518),g.mul(washes,.418)))
    c=g.ramp(pigment,list(zip((.164,.481,.744,.922),colo)))
    erode=g.mul(g.map(washes,.471,.74),g.map(fine,.282,.722,.365,1.))
    color=g.mix(c,dust,erode)
    wire(p,0,g.mix(color,g.mad(r,.535,.711),1,'MULTIPLY'))
    wire(p,'Coat Weight',g.map(grit,.26,.73,.244,.071))
    wire(p,'Coat Roughness',g.mad(fine,.18,.249))
    wire(p,'Roughness',g.map(washes,.19,.79,.354,.646))
    wire(p,'Normal',g.bump(grit,.00043,.479,g.bump(fine,.00146,.437,g.bump(grooved,.00165,.473))))
    return gmat
def shaded_side():
    chalk=basic('Pumice • under the eaves','d8d8d4',.736)
    p=bsdf(chalk);g=Net(chalk,-2385,881,6);co=g.tc()
    x,y,z=g.split(co)
    r=g.new('ObjectInfo').outputs['Random']
    splash=g.noise(g.vx(co,(3.671,2.14,1.353)),1.,5.976,.646,.398,w=r)
    pits=g.noise(co,161.17,4.91,.61,.455)
    smear=g.noise(g.vx(co,(19.,16.,.481)),1.,5.916,.563,.351,w=r)
    shade=g.add(g.mul(splash,.642),g.mul(smear,.358))
    wash=g.ramp(shade,[(.197,'b0ae9f'),(.412,'deddd8'),(.75,'f1ede6')])
    damp=g.map(g.mad(splash,.082,z),.036,.317)
    spots=g.mul(g.map(pits,.211,.371,.33,0),g.map(smear,.127,.714))
    color=g.mix(wash,(.349,.281,.241),spots,'MULTIPLY')
    wire(p,0,g.mix(color,g.mad(damp,.319,.681),1.,'MULTIPLY'))
    wire(p,'Normal',g.bump(pits,.001516,.521,g.bump(smear,.00063,.314)))
    rib=board_colour('Curved ribs • oiled hardwood',('231d19','432d24','624539','826551'),'756c5c')
    cross=board_colour('Lattice • salt-polished rails',('513721','977357','c5a37d','d2bea9'),'c3b5a1')
    door=board_colour('Entry • vertical grain',('55311a','97552c','c7824d','deb189'),'bf956a')
    seal=basic('Seal • charcoal rubber','27292a',.667)
    for i in range(4):
        m=M('Shingle • '+str(i));p=bsdf(m);g=Net(m,-2541,-1472,6)
        co=g.tc();r=g.new('ObjectInfo','A different exposure').outputs['Random']
        x,y,z=g.split(co)
        patina=g.noise(g.vx(co,(.741,.594,.824)),1.,5.337,.637,.426,w=r)
        dust=g.noise(g.vx(co,(15.412,1.137,1.132)),1.,6.8,.589,.184,w=r)
        splinter=g.noise(g.vx(co,(161.,11.57,9.81)),1.,3.7,.567,.531)
        value=g.add(g.mul(patina,.583),g.mul(dust,.417))
        aged=g.map(value,.38,.819,.146,.749)
        pale=g.mix('945331','be9069',g.map(splinter,.133,.853))
        color=g.mix(src(p.inputs[0]),pale,aged)
        wire(p,0,g.mix(color,g.mad(r,.531,.782),1.,'MULTIPLY'))
        wire(p,'Specular IOR Level',.207)
        wire(p,'Normal',g.bump(splinter,.00133,.663,g.bump(dust,.0083,.479)))
        wire(p,'Roughness',g.map(value,.167,.77,.538,.773))
    wall=O('146 / Swim ladder').data
    for i,m in enumerate(wall.materials):
        if m.name=='Chalk • satin':wall.materials[i]=chalk
    # Separate by piece, leaving the framed opening of 146 untouched.
    firstroom=O('146 / Arrival • curved privacy')
    standard=O('145 / Curved screen')
    def paint(o):
        me=o.data;pts=verts_of(me);old=list(me.materials)
        slots=[chalk,rib,cross,door]
        for mat in slots:me.materials.append(mat)
        start0=len(old)
        # White inner render behind the outer strip. Preserve mullions
        # and bracing, changing grain direction at each cut.
        for face in me.polygons:
            v=pts[list(face.vertices)];p=v.mean(0)
            x,y,z=p
            if y>1.45 or z>3.32:continue
            n=old[face.material_index].name
            if n.startswith('Headboard') and y<1.29:
                index=0 if x>-.981 or x<-4.52 else 3
                if y<1.204 and index==0:index=0
            elif n.startswith('Black ash'):
                index=2 if np.ptp(v[:,0])>.17 and y<=.61 else 1
            elif n.startswith('Chalk'):index=0
            elif y<=1.409 and x>=-3.44 and x<=-2.104:index=3
            else:continue
            face.material_index=start0+index
        orient_boards(me)
    paint(firstroom);paint(standard)
    zinc=M('Satin aluminium');steel=M('Brushed stainless')
    # A strip in front of each mortice, small enough to read at one metre.
    start(I)
    for l,h in [(-7.91,-4.34),(-1.551,7.592)]:
        for i,x in enumerate(np.arange(l,h,.835)):
            for j,z in enumerate([.167,.645,1.09,1.533,1.977,2.423]):
                yy=.436-.387*sin(z*pi/2.772)
                Q=T(x,yy-.056,z)@R(pi/2+atan(.387*pi/2.772*cos(z*pi/2.772)))
                lathe((0,0,0),[(.014,-.0022),(.014,.0021),(.012,.003),(.011,.003)],steel,12,Q)
                cyl((0,0,.003),.0083,.006,zinc,6,Q)
                cyl((0,0,.0063),.0032,.0005,seal,6,Q)
                if x+.88>h or (i+j)%2:continue
                # Part of the rail is proud of the spline. Ends are tenoned.
                yy=.436-.387*sin(z*pi/2.772)
                box((x+.4175,yy-.044,z),(.758,.047,.068),cross)
            box((x,.436,.012),(.097,.164,.027),rib)
            box((x,.436,.024),(.109,.157,.012),zinc)
    for x in (-7.92,7.91):
        box((x,1.288,.126),(.176,.248,.238),rib)
    for y in [1.72,4.37,6.74,9.62,11.93]:
        box((8.023,y,1.301),(.014,.011,2.666),chalk)
    for y in [1.51,4.824,7.84,11.78]:
        box((8.02,y,2.647),(.018,.04,.049),zinc)
    box((7.958,6.059,.027),(.167,12.121,.055),M('White-cast cement • trowelled'))
    # Very fine continuous shadow of the stop below the roof.
    box((-.023,1.196,2.932),(15.898,.042,.096),rib)
    brackets=finish('146 / Ribs, pegs and closure',.0018)
    orient_boards(brackets.data)
    start(I)
    # Keep the installed cove lights and door numerals. Remove only
    # the earlier simple proxy handle, its bar and two dot switches.
    def take_off(mesh,condition):
        bm=bmesh.new();bm.from_mesh(mesh)
        old=[v for v in bm.verts if condition(v.co)]
        bmesh.ops.delete(bm,geom=old,context='VERTS')
        bm.to_mesh(mesh);bm.free();mesh.update()
    take_off(O('145 / Rail and entrance').data,lambda v: .918<v.z<1.925 and v.y<2.)
    seen=set()
    for ob in list(D.objects):
        if ob.name.endswith(' / Latch') and ob.data not in seen:
            take_off(ob.data,lambda v:v.x>-3.)
            seen.add(ob.data)
    for z in [.287,1.216,2.189]:
        cyl((-3.382,1.318,z),.018,.138,steel)
    for k in range(9):
        x=-3.362+(k+.5)*.128
        box((x,1.321,1.226),(.1255,.021,2.413),door)
    box((-2.375,1.289,1.127),(.137,.059,.281),steel)
    box((-2.375,1.255,1.187),(.131,.017,.121),seal)
    cylinder=T(-2.375,1.24,1.055)@R(pi/2)
    cyl((0,0,0),.034,.089,zinc,21,cylinder)
    rod((-2.36,1.194,1.055),(-2.526,1.194,1.055),.0145,steel,16)
    box((-2.127,1.196,1.192),(.162,.084,.289),rib)
    box((-2.127,1.147,1.191),(.127,.021,.251),seal)
    for z in (1.169,1.239):
        cyl((0,0,0),.018,.012,steel,22,T(-2.127,1.134,z)@R(pi/2))
    box((-2.783,1.261,.012),(1.14,.164,.021),steel)
    kit=finish('Entry / detail prototype',.00139)
    orient_boards(kit.data)
    count=0
    for other in list(D.objects):
        if other.type!='MESH' or other.data!=standard.data:continue
        count+=1
        prefix=other.name.split(' / ')[0]
        for base,partname in [(brackets,'Ribs, pegs and closure'),(kit,'Lever and bell')]:
            o=obj(prefix+' / '+partname,base.data);o.matrix_world=other.matrix_world.copy()
    brackets.matrix_world=H
    drop(kit)
    assert count==28,count
    print('INFO front screens with fitted closures',count+1,flush=True)
shaded_side()
use('V  /  Standing and sitting')
def bridge_detail():
    B=O('145 / Curved screen').matrix_world.copy()
    preview('275 Out in the shade',B,(-2.185,-3.441,1.497),(-3.624,1.401,1.322),38,8,fstop=6.71)
    preview('276 Along the ribs',B,(.619,-.784,1.599),(-2.719,1.193,1.544),55,8,fstop=5.72)
    preview('277 Through the lattice',H,(-3.618,-1.046,1.371),(-3.091,1.414,1.504),43,8,fstop=5.2)
    preview('278 To the door',H,(-4.811,-4.793,1.579),(-2.263,.806,1.221),36,8,fstop=7.11)
    preview('279 Looking across the curve',N,point_at(91.34,-.735,1.524),point_at(107.75,2.62,1.112),44,8,fstop=7.11)
    preview('280 Sunburnt',N,point_at(111.341,-.39,1.035),point_at(114.07,-1.571,.313),43,8,fstop=6.74)
bridge_detail()
