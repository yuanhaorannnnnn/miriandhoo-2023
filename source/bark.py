"""Let the limbs and roots age with the main stem of the tree.
The coconut trunk scan formerly shared by the laurels remains on palms."""
def shore_wood():
    imgs=[pack(ROOT/'assets'/('bark_brown_02_'+name+'_4k.jpg'),'sRGB' if name=='diff' else 'Non-Color')for name in ['diff','disp','rough']]
    bark=basic('Calophyllum • longitudinal fissures','70625a',.77)
    trees=[]
    for me in D.meshes:
        if not me.name.startswith('Calophyllum / '):continue
        for i,m in enumerate(me.materials):
            if m and m.name=='Cocos / long scars':
                me.materials[i]=bark
                trees.append(me.name)
    print('INFO laurel prototypes',trees,flush=True)
    for i,m in enumerate((bark,M('Laurel • bark'))):
        p=bsdf(m);g=Net(m,-2706,-2267,6)
        u=g.tc();x,y,z=g.split(u)
        at=g.attr('Blade','Vector');w,v,k=g.split(at)
        r=g.new('ObjectInfo').outputs['Random']
        # Cylindrical unwrap for the fluted lower bole. On oblique limbs use
        # triplanar projection to avoid concentrating grain at a branch node.
        uv=g.xyz(g.mad(w,1.,r),g.mad(v,.413,g.mul(r,2.347)),0.) if i==0 else g.va(g.vx(u,(1.467,1.379,1.143)),g.vs((1.131,1.413,.481),r))
        def scan(im):
            t=g.tex(im,uv)
            if i:t.node.projection='BOX';t.node.projection_blend=.243
            return t
        color,height,roughness=[scan(im)for im in imgs]
        h=g.vd(color,(.221,.63,.149))
        wet=g.noise(g.vx(u,(2.3,3.4,1.66)),1.27,5.15,.668,.512)
        micro=g.noise(g.vx(u,(267.,214.,34.51)),1.022,4.77,.641,.381)
        lichens=g.noise(g.vx(u,(13.6,11.9,10.)),1.,5.47,.691,.413)
        lichen=g.map(g.add(g.mul(lichens,.51),g.mul(wet,.49)),.573,.687)
        pores=g.map(micro,.539,.176)
        patina=g.mix((.129,.112,.086),(.294,.31,.256),g.map(lichens,.461,.781))
        lower=g.map(z,-.061,.588,.468,1.)
        finish=g.mix(color,(.186,.157,.116),g.mul(pores,.332))
        finish=g.mix(finish,patina,g.mul(lichen,.769))
        finish=g.mix(finish,g.mad(r,.54,.647 if i else .71),1.,'MULTIPLY')
        wire(p,0,g.mix(finish,lower,1.,'MULTIPLY'))
        wire(p,'Roughness',g.map(roughness,.266,.81,.518,.823))
        wire(p,'Normal',g.bump(micro,.00369,.579,g.bump(height,.0273,.671)))
    # Small pivots in the pigments. Longer leaves get slight edge loss, as
    # well as the highlights of the glossy cuticle; share the same veins on
    # both faces, with light passing through the thinner parts.
    names=['Sea lettuce • sunlit','Laurel • mist','Beach lettuce • tips','Pisonia • young','Calophyllum • waxy','Coconut • outer','Coconut • opening frond','Pandanus • spines','Ti • burgundy']
    for i,tag in enumerate(names):
        m=M(tag);p=bsdf(m);g=Net(m,-2163,-1588,6)
        x,y,r=g.split(g.attr('Blade','Vector'))
        absy=g.math('ABSOLUTE',y)
        n=g.noise(g.tc(),61.71,3.675,.546,.146)
        roll=g.noise(g.tc(),5.327,3.64,.577,.768)
        edge=g.mul(g.map(absy,.786,1.),g.map(n,.451,.683))
        dry=g.mul(g.map(roll,.603,.837),g.map(x,.61,.916))
        decay=g.math('MAXIMUM',g.mul(edge,.451),g.mul(dry,.629))
        sun=src(p.inputs[0])
        fade=g.mix(sun,('976621' if i in [0,2,4]else '66451d'),decay)
        tint=g.mix(fade,(1.231,1.282,.863),g.map(n,.176,.76,.081,.727),'MULTIPLY')
        wire(p,0,tint)
        wire(p,'Roughness',g.map(n,.243,.716,.255,.491))
        wire(p,'Coat Weight',g.map(n,.46,.721,.126,.011))
        wire(p,'Normal',g.bump(n,.00064,.412,src(p.inputs['Normal'])))
        tr=first(g.nodes,'BSDF_TRANSLUCENT')
        wire(tr,0,g.mix(tint,(1.521,1.746,1.313),1.,'MULTIPLY'))
        tx=first(g.nodes,'MIX_SHADER')
        wire(tx,0,.344 if i not in (5,6,7) else .261)
        thinned=g.new('BsdfTransparent','Thin cuticle')
        wire(thinned,0,(.686,.862,.546))
        # Small directional fill through the leaf itself. The sun still
        # throws the full silhouette of a trunk, rib and individual blade.
        path=g.new('LightPath')
        out=first(g.nodes,'OUTPUT_MATERIAL')
        strength=g.map(roll,.22,.72,.091,.239) if i<5 else .091
        holes=g.mul(path.outputs['Is Shadow Ray'],strength)
        wire(out,0,g.shad(tx.outputs[0],thinned.outputs[0],holes))
shore_wood()
