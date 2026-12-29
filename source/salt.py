"""The sun-bleached planks on the guest terrace, and a pair of rubber sandals.
Weather and Saw cut are supplied by the fourth-edition builder. Use actual plank
coordinates to keep the grain from crawling across cuts or changing with angle.
"""
use('V  /  Shoes at the waterline')
def patio():
    o=O('146 / Deck •')
    m=basic('146 / raised grain • sun and spray','bcb9b1',.593)
    usemat(o,'146 / salt-washed teak',m)
    me=o.data
    rand=random.Random(120714)
    q=np.zeros((len(me.vertices),2),dtype='f')
    co=verts_of(me)
    weather=np.empty((len(me.vertices),3),'f')
    me.attributes['Weather'].data.foreach_get('vector',weather.ravel())
    groups=np.where(weather[:,2]>0.002)[0].reshape(-1,16)
    for ids in groups:
        v=co[ids]
        width=max(v[:,1])-min(v[:,1])
        v0=v[:,0].min()
        band=rand.randrange(5)
        planks=(.0084,.2018,.4005,.6013,.8004,.9961)
        l,r=planks[band]+.008,planks[band+1]-.011
        px,py=(v[:,1]-v[:,1].min())/width, v[:,0]-v0
        if rand.random()>.5:px=1-px
        q[ids,0]=l+(r-l)*px
        q[ids,1]=rand.uniform(-.5,.5)+py*rand.uniform(.386,.583)*rand.choice([-1,1])
    gids=me.uv_layers.get('Sea grain') or me.uv_layers.new(name='Sea grain')
    idx=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',idx)
    gids.data.foreach_set('uv',q[idx].ravel())
    me.uv_layers.active=me.uv_layers.get("Saw cut")
    me.uv_layers.active.active_render=True
    g=Net(m,-3390,910,6)
    uv=g.new('UVMap',uv_map='Sea grain').outputs[0]
    old=g.new('UVMap',uv_map='Saw cut').outputs[0]
    def scan(suffix):
        return g.tex(pack(ROOT/'assets'/('wood_planks_grey_'+suffix+'_4k.jpg'),'sRGB' if suffix=='diff' else 'Non-Color'),uv)
    sample=scan('diff');creases=scan('nor_gl');shine=scan('rough')
    oldm=M('146 / salt-washed teak')
    albedo=next(n.image for n in oldm.node_tree.nodes if n.type=='TEX_IMAGE' and '_diff' in n.image.name)
    wood=g.tex(albedo,old)
    t,v,shade=g.split(g.attr('Weather','Vector'))
    x,y,z=g.split(g.tc())
    streak=g.noise(g.vx(uv,(61,3.07,1)),1.,4.3,.566,.273)
    salt=g.noise(g.vx(uv,(16,1.769,1)),1.,4.7,.62,.135)
    thread=g.noise(g.vx(uv,(288.,17.8,1)),1.,3.77,.565,.29)
    split=g.noise(g.vx(uv,(141.,2.45,1)),1.,4.1,.711,.192)
    scuff=g.mad(g.math('ABSOLUTE',g.sub(t,.5)),-.146,.064)
    light=g.add(g.add(g.mul(shade,.188),g.mul(salt,.372)),g.mul(streak,.431))
    patina=g.add(light,g.mul(g.vd(sample,(.2126,.7152,.0722)),2.393))
    patina=g.add(g.add(patina,g.mul(g.vd(wood,(.21,.7,.09)),.611)),scuff)
    patina=g.add(patina,g.mad(thread,.228,-.156))
    wash=g.ramp(patina,[(.217,'312a23'),(.521,'45372c'),(.661,'716a5f'),(.753,'b4b4af'),(.811,'e2e6e7'),(.893,'ffffff')],name='Fibre bleaching')
    # More salt accumulates near the water, with occasional dark fissures.
    fissure=g.map(split,.486,.321)
    grain=g.mix(wash,(.181,.164,.154),g.mul(fissure,.781),'MULTIPLY')
    ends=g.map(g.math('ABSOLUTE',g.sub(v,.5)),.493,.501,.0,.321)
    dry=g.mix(grain,'493626',ends,'MULTIPLY')
    haze=g.noise(g.vx(g.tc(),(3.314,4.336,4.)),1.,6.1,.68,.527)
    pool=g.map(x,-1.328,-.764)
    mist=g.mul(pool,g.map(haze,.479,.684),clamp=True)
    p=bsdf(m)
    wire(p,0,g.mix(dry,(.49,.46,.38),g.mul(mist,.83),'MULTIPLY'))
    ss=g.new('NormalMap','Saw relief',space='TANGENT',uv_map='Sea grain')
    wire(ss,'Color',creases);wire(ss,'Strength',.583)
    norm=g.bump(split,.0027,.671,ss.outputs[0])
    norm=g.bump(thread,.000666,.421,norm)
    wire(p,'Normal',norm)
    wire(p,'Roughness',g.sub(g.map(shine,.286,.914,.412,.782),g.mul(mist,.23)))
    wire(p,'Specular IOR Level',.321)
    wire(p,'Coat Weight',g.mul(mist,.18));wire(p,'Coat Roughness',.164)
    # Closely spaced sunk fixings around the corner, never floating over seams.
    steel=basic('Fixings • star recess','5c5649',.424,.849)
    seal=basic('Teak • dowel shadow','3c352c',.619)
    start(H)
    for j in range(16):
        y=9.927+(j+.5)*.13725
        for x in (-1.768,-2.813,-3.808,-4.94,-5.96,-7.71):
            y0=y+(.025 if j%2 else -.025)+rand.uniform(-.004,.004)
            # Witness ring and two small arcs on opposite sides of the inset.
            X=T(x,y0,-.00167,rand.random()*pi)
            lathe((0,0,0),[(.0,.0),(.0057,.0),(.0054,.000113),(.0039,.00014)],seal,19,X)
            lathe((0,0,0),[(.004,.0),(.00367,.00029),(.00296,.00034),(.00193,.00032),(.00164,.00012)],steel,19,X)
            for b in [0.,pi/2]:box((0,0,.00019),(.0041,.00068,.00022),seal,X@T(a=b))
    finish('146 • exposed fasteners at the end boards')
def shoes():
    old=O('146 / Shell pink')
    name=old.name;drop(old)
    m=basic('Hibiscus • foam sole, worn heel','dc948a',.527)
    g=Net(m,-1312,475,5)
    u=g.tc();pores=g.noise(u,647.,2.73,.644,.235)
    finish1=g.noise(u,15.1,4.,.65,.47)
    p=bsdf(m)
    x,y,z=g.split(u)
    tone=g.ramp(g.add(g.mul(pores,.432),g.mul(finish1,.568)),[(.21,'cd8585'),(.557,'efaca5'),(.912,'ffbdb4')])
    wire(p,'Base Color',g.mix('975451',tone,g.map(z,.0013,.008)))
    wire(p,'Normal',g.bump(pores,.000273,.424))
    rubber=basic('Shell pink • gloss strap','783f43',.319,Coat_Weight=.214,Coat_Roughness=.197)
    sole=basic('Rosegum • underside','a26960',.677)
    start(H)
    for sign,x,y,theta in [(1,-.894,10.986,-1.283),(-1,-.9295,11.134,-1.165)]:
        B=T(x,y,0,theta)
        contour=spline([(-.036,-.119),(-.024,-.132),(-.006,-.138),(.018,-.135),(.035,-.123),(.042,-.098),(.037,-.037),(.043,.016),(.052,.062),(.048,.092),(.031,.118),(.011,.128),(-.016,.126),(-.037,.11),(-.05,.076),(-.048,.026),(-.04,-.032),(-.042,-.093)],5,True)
        def at(x,y,z):
            a=B@V((x*sign,y,z))
            a.z+=.00021 if a.x>-.879 else -.00164
            a.z+=.0018*(abs(y)/.14)**5+.0015*(abs(x)/.056)**3
            return a
        sections=[(.002,.0),(.746,0),(.968,.00028),(.9987,.00216),(1,.0051),(.992,.0094),(.974,.0119),(.928,.0129),(.612,.0134),(.1,.0125),(.001,.0123)]
        rows=[[at(pt.x*k,pt.y*k,z)for pt in contour]for k,z in sections]
        grid(rows[:5],sole,True,True,sign<0)
        grid(rows[4:],m,True,True,sign<0)
        # Oval-section thong, a little tension near the toe peg.
        for side in [-1,1]:
            path=spline([(side*.029,-.049,.009),(side*.031,-.046,.015),(side*.034,-.016,.032),(side*.029,.027,.044),(side*.014,.06,.043),(-.006+.005*side,.087,.03),(-.005+.002*side,.089,.014),(-.005,.089,.009)],7)
            rows=[]
            for j,pt in enumerate(path):
                tangent=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
                lat=tangent.cross(V((1.,0,0))).normalized()
                front=tangent.cross(lat)
                rows.append([at(*(pt+lat*(.0066*cos(k*tau/14))+front*(.00221*sin(k*tau/14)))) for k in range(14)])
            grid(rows,rubber,True,True,sign<0)
    finish(name)
patio();shoes()
