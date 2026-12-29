"""A spice shelf seen at eye height from the pass. A few working marks and
generic ingredient names. No scanned labels or branded products."""
use('V  /  At the counter')
def spice_pantry():
    import bmesh
    assembly=O('Hawker / Produce • preserves')
    p=verts_of(assembly.data)
    assert np.allclose(np.asarray(Pass),np.asarray(assembly.matrix_world),atol=.0001)
    # Remove the straight-sided bottles behind the pass. They used to stop
    # above the top. Preserve all measured produce and crate indices.
    idx=np.flatnonzero(p[:,1]<-2.)
    assert len(idx)>500 and min(idx)>max(assembly['Produce ends'])
    assert np.all(np.diff(idx)==1)
    bm=bmesh.new();bm.from_mesh(assembly.data)
    bmesh.ops.delete(bm,geom=[k for k in bm.verts if k.co.y<-2.],context='VERTS')
    bm.to_mesh(assembly.data);bm.free();assembly.data.update()
    assert np.array_equal(p[:int(min(idx))],verts_of(assembly.data)[:int(min(idx))])
    glass=thin_glass('Spices • cylindrical flint glass',(.942,.985,.973),1.49,.035,(.856,.899,.827))
    silk=basic('Spices • matt paper','f4e8cd',.642)
    gold=basic('Spices • brass line','a78b44',.34,.691)
    coal=basic('Spices • ink','302118',.684)
    sand=basic('Spices • bark','90431a',.643)
    tag_bg=basic('Spices • green ink','294123',.388)
    leaf=basic('Curry leaf • glossy','374d17',.39)
    steel=M('Brushed stainless');lid=M('Satin aluminium')
    top=[M('Produce • '+key) for key in ('lime','mango','chili','leaves','ginger')]
    rr=random.Random(4137);U=rr.uniform
    def label(A,r,y,z,name,size,mat):
        # Convert the built-in Blender typeface to curved strokes on the mesh.
        f=D.curves.new('Kitchen tags','FONT')
        f.size=size;f.align_x='CENTER';f.align_y='CENTER';f.body=name;f.resolution_u=3;f.space_character=1.12
        ob=obj('Spice note',f)
        dg=bpy.context.evaluated_depsgraph_get()
        m=ob.evaluated_get(dg).to_mesh()
        co=verts_of(m)
        m.calc_loop_triangles()
        phi=co[:,0]/r
        pts=np.stack((-np.sin(phi)*r,y+np.cos(phi)*r,z+co[:,1]),1)
        q=np.array(A,'d')
        add((pts@q[:3,:3].T+q[:3,3]).tolist(),[tuple(p.vertices)for p in m.loop_triangles],mat)
        ob.evaluated_get(dg).to_mesh_clear()
        D.objects.remove(ob,do_unlink=True);D.curves.remove(f)
    # Worktop .954 m plus half the thickness of its 53 mm slab.
    start(Pass)
    lots=[('CUMIN','986537','40230c'),('SESAME','d3bb9b','a77948'),('PEPPER','443a25','130d08'),
          ('CLOVE','5c3827','21150e'),('CHILLI','da4921','6b1607'),('CARDAMOM','989540','536110'),
          ('SESAME','d9bc8b','8c5626'),('ANISE','764420','321805'),('CORIANDER','c3985c','624012'),
          ('SALT','edeadf','b4a598'),('CHILLI','b32d0b','73180e'),('TURMERIC','f39b12','a44706')]
    for j,(name,col,shade)in enumerate(lots):
        x=-2.502+j*.188+U(-.006,.006)
        C=T(x,-2.596+U(-.034,.038),.98055,U(-.188,.173))
        face=basic('Spices • '+name.lower()+' '+str(j),col,.654)
        g=Net(face,-1539,280,5);b=bsdf(face)
        co=g.tc()
        seeds=g.noise(co,237.,3.216,.624,.528)
        wire(b,0,g.mix(shade,col,g.map(seeds,.351,.62)))
        wire(b,'Normal',g.bump(seeds,.0046,.829))
        lathe((0,0,0),[(.0,.003),(.056,.0016),(.062,.0),(.067,.00013),(.072,.003),(.074,.008),(.075,.021),(.0755,.209),(.074,.221),(.067,.229),(.058,.233),(.058,.243),(.06,.246),(.06,.254),(.056,.257),(.053,.254),(.054,.233),(.07,.219),(.071,.209),(.071,.021),(.067,.014),(.053,.01),(.0,.0092)],glass,55,C)
        h=U(.149,.199) if j!=9 else .121
        lathe((0,0,0),[(0,.0093),(.052,.0102),(.066,.0142),(.0702,.021),(.07035,.104),(.07024,h-.013),(.07,h-.002),(.061,h),(.036,h+.004),(.0,h+.007)],face,47,C)
        # Shifting fill levels, rolled lip, stop, seal and stamped cover.
        lathe((0,0,0),[(.057,.235),(.062,.235),(.063,.237),(.062,.255),(.065,.257),(.066,.261),(.064,.264),(.056,.265),(.055,.262),(.021,.262),(.0,.263)],steel,41,C)
        for z in (.237,.247,.256):cyl((0,0,z),.0634,.001117,lid,36,C)
        for i in range(60):
            a=tau*i/60.;rod((.0621*cos(a),.0621*sin(a),.239),(.0621*cos(a),.0621*sin(a),.255),.00069,lid,4,C)
        for i in range(132):
            a=U(.0,tau);d=sqrt(U(.0,1.))*.0671;r=U(.001,.0036)
            C1=C@T(d*cos(a),d*sin(a),h+.0063*(1-d*d/.00391)+U(-.0006,.001),U(-pi,pi))
            oval(C1,(.0,.0,.0),(r,r*(.38 if j in (4,6) else .92),.61*r),face if i%9 else top[4],6)
        # Face direction is +Y. Paper wraps only around the front.
        for z,h0,span,r,m in [(.10,.065,.91,.0761,silk),(.128,.0011,.844,.07635,gold),(.072,.0011,.844,.07635,gold),(.084,.00068,.186,.07635,tag_bg)]:
            rows=[[C@V((r*sin(a),r*cos(a),z+t*h0))for a in np.linspace(-span,span,32)]for t in (-.5,.5)]
            grid(rows,m,True,False,True)
        label(C,.07662,0.,.101,name,.0145,coal)
    finish('Hawker / Spice glass • pantry at the marble return')
    # A low two tier rack in the recess. The rear of the bench ends at -3.23.
    start(Pass)
    for x in (-2.326,-1.216):
        box((x,-2.966,1.186),(.026,.291,.408),steel)
    box((-1.771,-2.979,1.393),(1.172,.329,.024),M('Sapele • dressed'))
    for j in range(10):
        C=T(-2.246+j*.106,-2.917,1.405,U(-.153,.162))
        r=U(.036,.043)
        profiles=[(.001,.00007),(.03,.00004),(r,.004),(r,.117),(r-.003,.12),(.032,.123),(.02,.124),(.001,.124)]
        lathe((0,0,0),profiles,silk if j%3 else tag_bg,27,C)
        for z in (.006,.117):cyl((.0,.0,z),r+.0004,.0041,gold,28,C)
        for z in (.027,.036,.083,.096):cyl((.0,.0,z),r+.00024,.0016,gold if j%3 else silk,30,C)
    for j in range(6):
        # Stem and two folded blades stand just inside an open ceramic cup.
        A=T(-.609,-2.997,.9806)
        if j==0:
            lathe((0,0,0),[(0,.003),(.047,.0),(.059,.01),(.077,.13),(.082,.172),(.083,.18),(.075,.18),(.066,.124),(.046,.017),(.0,.017)],M('Spun celadon'),36,A)
        C=A@T(a=j*2.39)
        stem=V((.0,.0,.031));anchor=V((U(.068,.119),.0,U(.364,.485)))
        rod(stem,anchor,.00219,leaf,7,C,.00171)
        for i in range(5):
            o=stem.lerp(anchor,.618+.077*i)
            for sign in (-1,1):
                rows=[];L=U(.097,.164)
                for t in np.linspace(.0,1.,8):
                    rows.append([C@(o+V((t*.067+.0195*v*sin(pi*t),t*L*sign,.056*t-.117*t**2+.0048*abs(v))))for v in (-1,0,1)])
                grid(rows,leaf,True,False,sign<0)
    finish('Hawker / Shelf at the pass',.00071)
spice_pantry()
