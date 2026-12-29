"""Fit the spillway from both ends of the terrace. Preserve the hotel net
water dimensions. Every task touching the pool is in the same rigid frame:
the breakfast basket, viewfinders, slotted return, overflow and submerged step.
The rail, sandals and the dry boards at the end of the terrace stay fixed."""
if 'cycle_values' not in globals():part('keywave')
if 'resolve' not in globals():part('level')
import bmesh
def set_rim():
    cal=json.loads((ROOT/'calibration/squall.json').read_text())
    dry=round(cal['freeboard'],3)
    move=round(cal['lip_dy'],3)
    drop_z=.023-dry
    assert move==-.42 and dry==.110
    o=O('146 / Deck • open joints')
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    remove=[]
    for v in bm.verts:
        x,y,z=v.co
        if x>-.877 and 9.9267<y<10.237 and z>-.071:remove.append(v)
        elif -1.<x<8 and (abs(y-9.8585)<.0001 or abs(y-10.3055)<.0001) and -.294<z<-.05:
            v.co.y+=move
    # The bearing piece has two vertices per elevation on each side; it
    # shares neither screws nor vertices with the sawn 16-point strips.
    for v in list(remove):
        if abs(v.co.z+.0515)<.0001 and abs(v.co.y-10.3055)<.0001:remove.remove(v)
    print('INFO dry boards trimmed',len(remove),me.users,flush=True)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
    o=O('146 / Infinity • submerged')
    me=o.data
    p=verts_of(me)
    tags=np.zeros(len(p),'i')
    for poly in me.polygons:tags[list(poly.vertices)]=poly.material_index
    x,y,z=p.T
    # The slim left-hand curb extends to meet the last existing plank.
    for i,m in enumerate(me.materials):
        pick=tags==i
        if m.name=='Dry coping • fine aggregate':
            # The stone nosing has a real 119 mm downstand. Screen the
            # end cut of the final course from both sides of the pool.
            z[pick&(y>10.)&(y<10.36)&(np.abs(z+.03)<.0001)]=-.119
            inside=pick&(x<-.6445)&(y>11.93)
            side=pick&(x<-.6445)&(np.abs(y-9.929)<.0002)
            y[side]=9.704
            pick=pick & ~inside & ~side
        y[pick]+=move
        if m.name.startswith(('Infinity • pool','Pool • enamelled','Tempered','Pool • cast lining')):
            z[pick&(z>-.51)]+=drop_z
        if m.name.startswith('Tile • turquoise'):z[pick&(z>-.128)]+=drop_z
    me.vertices.foreach_set('co',p.ravel());me.update()
    # The shelf across the lower riser stays at its original height.
    resolve(move,-dry)
    o=O('146 • Floating breakfast')
    delta=H.to_3x3()@V((0,move,drop_z))
    for fc in o.animation_data.action.fcurves:
        if fc.data_path!='location':continue
        for k in fc.keyframe_points:k.co.y+=delta[fc.array_index]
        fc.update()
    for i in (71,72,73,81,82,104,105,151):
        cam=shot(i);cam.location+=delta
    x,y,h,theta,tilt,roll,lens=cal['camera']
    t,b,r=map(radians,(theta,tilt,roll))
    f=H.to_3x3()@V((cos(t)*cos(b),sin(t)*cos(b),sin(b)))
    o=shot(74);o.location=H@V((x,y,h))
    o.rotation_euler=(f.to_track_quat('-Z','Y').to_matrix()@R(r,'Z').to_3x3()).to_euler()
    o.data.lens=lens
    # Move the real submerged light strips, their four ceramic inserts
    # and the matching fixtures into the same niches as the cast shell.
    strips=[v for v in D.objects if v.name.startswith('Afterglow / House lights')]
    assert len(strips)==29 and len(set(v.data for v in strips))==1
    mesh=strips[0].data;verts1=verts_of(mesh)
    verts1[verts1[:,1]>10.,1]+=move
    mesh.vertices.foreach_set('co',verts1.ravel());mesh.update()
    washes=[v for v in D.objects if v.name.startswith('Pool wash / ')]
    assert len(washes)==29
    blocks=[v for v in D.objects if ' / Infinity • submerged' in v.name]
    for lamp in washes:
        closest=min(blocks,key=lambda v:(v.matrix_world@V((3.938,10.624,-.482))-lamp.location).length)
        dist=(closest.matrix_world@V((3.938,10.624,-.482))-lamp.location).length
        assert dist<.0003,(lamp.name,dist)
        lamp.location+=closest.matrix_world.to_3x3()@V((0,move,0))
    mat=M('Infinity • pool');g=Net(mat,-1733,-14750,6)
    # Advance all shader masks with the mould. Preserve the separate
    # world-metric wave field shared with the caustic illumination.
    for node in list(g.nodes):
        if node.type!='TEX_COORD' or node.object:continue
        out=node.outputs['Object'];sockets=[l.to_socket for l in out.links]
        if not sockets:continue
        v=g.va(out,(0.,-move,-drop_z))
        for sock in sockets:setval(sock,v)
    g=Net(mat,-2047,-16821,7)
    n=g.nodes;overcast=n['Rain at the pool'].outputs[0]
    st=n['Mix Shader']
    xt,yt,zt=g.split(g.tc())
    liquid=g.map(yt,11.57,11.469)
    tone=g.mul(liquid,overcast)
    wire(st,0,g.mul(src(st.inputs[0]),g.mad(tone,-.283,1.)))
    for t,col in [('Refraction BSDF',(.481,.907,.882)),('Glossy BSDF',(.793,.983,.976))]:
        wire(n[t],'Color',g.mix(src(n[t].inputs['Color']),col,tone))
    # The eddy of the overflow travels back across the first two steps.
    normal=src(n['Fresnel'].inputs['Normal'])
    X,Y,Z=g.split(normal)
    wind=g.mul(g.map(yt,11.119,11.579,.313,.854),overcast)
    norm=g.vm('NORMALIZE',g.xyz(X,Y,g.math('DIVIDE',Z,g.add(1.,wind))))
    v=g.va(g.tc(),g.vs((.077,-.264,.079),g.elapsed('Downwind')))
    wr=g.noise(g.vx(v,(53.4,36.7,4.)),1.,3.71,.554,.153)
    norm=g.bump(wr,.0026,g.mul(overcast,g.map(yt,10.418,11.584,.431,.942)),norm)
    for k in ('Fresnel','Glossy BSDF','Refraction BSDF'):wire(n[k],'Normal',norm)
    mat=M('Open lagoon • capillary waves');g=Net(mat,-2056,-15070,5)
    ref=g.nodes['Refraction BSDF'];refl=g.nodes['Reflecting sky']
    st=g.nodes['Squall • east'].outputs[0]
    wire(ref,'Color',g.mix(src(ref.inputs['Color']),(.821,1.015,.949),st,'MULTIPLY'))
    # Keep all keyed sky states on the actual input. Linking a static
    # value here would carry a sunny reflection into the overcast view.
    for fc in mat.node_tree.animation_data.action.fcurves:
        if fc.data_path!=refl.inputs['Color'].path_from_id('default_value'):continue
        for k in fc.keyframe_points:
            if 948<=k.co.x<=1024:k.co.y*=(.952,.993,.998,1.)[fc.array_index]
        fc.update()
    # A little less chalk in the exposed boards at glancing incidence.
    m=M('146 / raised grain • sun and spray');g=Net(m,-1103,-2750,6);p=bsdf(m)
    source=src(p.inputs[0])
    wire(p,0,g.mix(source,(.243,.211,.177),.209))
    # The sandals are slightly shorter than the adult unisex pair
    # used as a proxy. Retain their actual stance at the slotted joint.
    m=O('146 / Shell pink').data
    p=verts_of(m)
    assert len(p)%2==0
    for pts,xc,yc,xd,yd in zip(np.split(p,2),[-.894,-.9295],[10.986,11.134],[-.015,-.021],[.015,-.004]):
        foot=pts[:,0]>-.879
        pts[:,0]=xc+(pts[:,0]-xc)*.893+xd
        pts[:,1]=yc+(pts[:,1]-yc)*.886+yd
        pts[:,2]+=.00185*((pts[:,0]>-.879).astype('f')-foot.astype('f'))
    m.vertices.foreach_set('co',p.ravel());m.update()
    print('INFO pool local water surface y,z',10.348+move,11.988+move,-dry,flush=True)
set_rim()
