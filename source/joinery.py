part("orient")
def shapers():
    tablecloth=[('Sungkai • chair','4b301d','865331','b08356'),('Sungkai • cross rail','412919','7a4a26','a67142'),
                ('Lacquered teak 0','542a19','915d34','bd8d61'),('Lacquered teak 1','492a16','875532','b88858'),
                ('Lacquered teak 2','54321d','946238','c68e5b'),('Counter • trailing oak','391e10','704025','965a32')]
    select=[k for k,_,_,_ in tablecloth]+['Faded turquoise • lacquer']
    touched=set()
    for o in list(D.objects):
        if o.type=='MESH' and o.data not in touched and any(m and m.name in select for m in o.data.materials):
            orient_boards(o.data);touched.add(o.data)
    print('INFO board domains',len(touched),flush=True)
    im=next(m for m in D.images if m.name.startswith('wood_table_001_diff'))
    rough=next(m for m in D.images if m.name.startswith('wood_table_001_rough'))
    for title,dark,mid,pale in tablecloth:
        m=M(title)
        p=bsdf(m);g=Net(m,-2793,-1910,6)
        uv=g.attr('Grain axis','Vector')
        outer=title.startswith('Lacquered')
        ply=g.tex(im,uv)
        roughfield=g.tex(rough,uv)
        grain=g.vd(ply,(.27,.646,.084))
        cross=g.noise(g.vx(uv,(101.,3.7,1.)),1.337,5.36,.546,.21)
        soft=g.noise(g.vx(uv,(3.922,.558,5.)),2.031,4.792,.612,.527)
        strain=g.noise(g.vx(uv,(523,27.6,10)),1,3.477,.611,.11)
        fibre=g.add(g.mul(cross,.529),g.add(g.mul(strain,.216),g.mul(soft,.278)))
        pattern=g.add(g.map(grain,.0,.117,.0,.613,'LINEAR'),g.mul(fibre,.721))
        cut=g.ramp(pattern,[(.14,dark),(.513,mid),(.916,pale)])
        varnish=g.map(roughfield,.03,.74,.224 if outer else .328,.462 if outer else .547)
        damage=g.map(fibre,.412,.189,.031,.441)
        body=g.mix(cut,(.353,.285,.216),damage,'MULTIPLY')
        patina=g.noise(g.tc(),13.7,5.877,.659,.215)
        bs=g.mix(body,'bd9976',g.mul(g.map(patina,.594,.742),.142))
        wire(p,'Base Color',bs)
        wire(p,'Roughness',g.mad(patina,.096,varnish))
        wire(p,'Coat Weight',.397 if outer else .128);wire(p,'Coat Roughness',g.mad(strain,.1,.193 if outer else .283))
        wire(p,'Normal',g.bump(strain,.00017,.361,g.bump(grain,.00112,.415)))
    m=M('Faded turquoise • lacquer');g=Net(m,-1820,-1618,6);p=bsdf(m)
    uv=g.attr('Grain axis','Vector');x,y,z=g.split(g.tc())
    grain=g.noise(g.vx(uv,(151.,9.3,6.35)),1.,4.1,.561,.217)
    freckles=g.noise(g.tc(),139,4.6,.612,.189)
    worn=g.mul(g.map(freckles,.599,.719),g.map(grain,.58,.748))
    dye=g.ramp(grain,[(.26,'15687a'),(.531,'248a94'),(.729,'42a2aa')])
    wire(p,0,g.mix(dye,'b38d54',worn))
    wire(p,'Roughness',g.mad(freckles,.271,.223))
    wire(p,'Normal',g.bump(grain,.000215,.489))
    wire(p,'Coat Weight',.291);wire(p,'Coat Roughness',.293)
def eaves():
    # The two closest chairs need visible cross bolts and a cap over the arm end.
    use('V  /  Under the two palms')
    metal=basic('Hawker • lightly pitted stainless','9f9986',.329,.871)
    screw=basic('Hawker • recess','443c31',.564,.443)
    marks=[]
    for i in range(1,18):
        o=O('Hawker / Teak table '+str(i).zfill(2))
        me=o.data;pts=verts_of(me)
        if len(pts)!=800:continue
        for start0 in (96,448):
            r=pts[start0:start0+4].mean(0);f=pts[start0+8:start0+12].mean(0)
            yaw=atan2(-(f-r)[0],(f-r)[1])
            pt=r-T(a=yaw)@V((-.227,-.303,0))
            marks.append(T(*pt,yaw))
    start(K)
    for a in marks:
        for sign in [-1,1]:
            c=a@T(.227*sign,0,0)
            for y,z in [(-.236,.283),(.005,.259),(.176,.40)]:
                # Locate the crossings rather than embedding caps in the seat.
                if z!=.259:continue
                tan=(.259)/(.467-( -.046 if a.translation.z<-.18 else -.006))
                y=.231+(-.162-.231)*tan
                x=.021*sign
                B=c@T(x,y,z)@R(sign*pi/2,'Y')
                lathe((0,0,0),[(.009,-.001),(.009,.001),(.0068,.002),(.0068,.004),(.0051,.0054),(.0025,.0054),(.0025,.004)],metal,16,B)
                cyl((0,0,.00431),.00238,.00025,screw,6,B)
    if marks:finish('Hawker / Folding chair bolts')
shapers();eaves()
