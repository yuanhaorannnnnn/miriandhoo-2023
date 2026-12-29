"""Ulin over the water. Preserve the physical joints, fastenings, and
handrail openings. Those details should read in the raking sunlight."""
def grey_boardwalk():
    # Both scan sets are already packed by the earlier timber passes.
    wh=next(m for m in D.images if m.name.startswith('wood_planks_grey_diff'))
    wr=next(m for m in D.images if m.name.startswith('wood_planks_grey_rough'))
    for name,grade,colours in [
        ('Ulin / foot-polished grey',0,('35241a','624532','846448','a38666','baa68d','d6cbb5')),
        ('Handrail / sun-bleached ulin',1,('2c2825','524940','746c5f','99978d','b6b8b8','dedfd9')),
        ('Kick board / honeyed sealer',2,('563319','815226','a4682d','b48247','d8a55e','e4c186'))]:
        m=M(name);g=Net(m,-2793,-2241,7);p=bsdf(m)
        uv=g.new('UVMap','One plank at a time',uv_map='Saw cut').outputs[0]
        t,l,shade=g.split(g.attr('Weather','Vector'))
        # The phase is tied to each cut board, including rails which turn around a bay.
        shear=g.mad(shade,6.356,.134)
        channel=g.math('FLOOR',g.mul(shade,5.534))
        warped=g.xyz(g.add(g.mad(t,.179,.011),g.mul(channel,.1995)),g.add(g.mul(l,1.395 if not grade else .491),shear),shade)
        bleached=g.tex(wh,warped)
        rough=g.tex(wr,warped)
        grain=g.vd(bleached,(.213,.718,.069))
        dark=g.vd(g.nodes['Image Texture'].outputs[0],(.21,.72,.07))
        # Both diffuse scans are linearised once by Blender. Rake marks and
        # small split ends modulate the finish in the grain's tangent frame.
        cut=g.noise(g.vx(warped,(312.,4.85,.74)),1.,4.56,.619,.326)
        length=g.noise(g.vx(warped,(61.,2.29,.74)),1.,6.17,.534,.18)
        fuzz=g.noise(g.vx(warped,(1294.,13.7,.39)),1.,3.26,.53,.169)
        cracks=g.map(cut,.317,.21)
        marks=g.noise(g.tc(),9.23,5.77,.647,.831)
        salt=g.noise(g.tc(),4.196,6.71,.582,.561)
        wear=g.map(g.add(g.mul(marks,.448),g.mul(salt,.552)),.539,.704)
        end=g.math('ABSOLUTE',g.sub(l,.5))
        knots=g.add(g.mul(g.map(dark,.025,.281),.239),g.mul(g.map(grain,.006,.142),.327))
        value=g.add(knots,g.add(g.mad(shade,.386,-.083),g.add(g.mul(length,.222),g.mul(cut,.214))))
        material=g.ramp(value,list(zip((.17,.337,.483,.636,.739,.89),colours)),'Salt in the grain')
        wash=g.mul(wear,g.add(.277,g.mul(g.map(g.math('ABSOLUTE',g.sub(t,.481)),.33,.496),.361)))
        d=g.mix(material,'dcd8ca',g.mul(wash,.886 if grade==0 else .457))
        d=g.mix(d,(.161,.127,.093),g.mul(cracks,.796),'MULTIPLY')
        d=g.mix(d,'312318',g.mul(.352,g.map(end,.451,.497)),'MULTIPLY')
        r0=g.map(rough,.14,.93,.364,.709)
        d=g.mix(d,g.map(fuzz,.184,.816,.513,1.301),.577,'MULTIPLY')
        # A warm darker central path from footwear; more salt at the seaward strip.
        if grade==0:
            w=g.map(end,.268,.474,.828,.0)
            tint=g.mix((1.084,1.129,1.175),(.824,.781,.742),g.mul(w,g.map(salt,.19,.651)))
            d=g.mix(d,tint,1.,'MULTIPLY')
            r0=g.add(r0,g.mad(w,-.14,.057))
        corner=g.map(g.math('ABSOLUTE',g.sub(t,.5)),.474,.498)
        wire(p,0,g.mix(d,(.471,.423,.378),g.mul(corner,.652),'MULTIPLY'))
        wire(p,'Roughness',g.add(r0,g.mad(marks,.122,-.017)))
        wire(p,'Specular IOR Level',.211 if not grade else .289)
        old=src(p.inputs['Normal'])
        norm=g.bump(g.sub(cut,g.mul(cracks,.421)),.00221,.51,old)
        norm=g.bump(grain,.00403,.518,norm)
        wire(p,'Normal',g.bump(fuzz,.00034,.447,norm))
    return
grey_boardwalk()
def at_sea():
    # In the almost horizontal views from the bridge the original offshore
    # component was uniformly cobalt. Use a less saturated reflected field.
    light=s.world.node_tree
    tracks=light.animation_data.action.fcurves
    fair=tracks.find(light.nodes['Fair-weather filling'].outputs[0].path_from_id('default_value'))
    early=tracks.find(light.nodes['Morning break'].outputs[0].path_from_id('default_value'))
    sea=M('Open lagoon • capillary waves')
    n=Net(sea,-1254,-13662,5)
    keytag=n.new('Value','Under the jetty').outputs[0]
    keyed(keytag,[(p.co.x,float(.51<fair.evaluate(p.co.x)<.8 and early.evaluate(p.co.x)<.5))for p in fair.keyframe_points])
    spec=n.nodes['Reflecting sky']
    for fc in sea.node_tree.animation_data.action.fcurves:
        if fc.data_path!=spec.inputs['Color'].path_from_id('default_value'):continue
        for pt in fc.keyframe_points:
            if .51<fair.evaluate(pt.co.x)<.8:pt.co.y=(.326,.427,.394,1.)[fc.array_index]
        fc.update()
    ref=n.nodes['Refraction BSDF']
    wire(ref,'Color',n.mix(src(ref.inputs['Color']),(1.036,1.,.825),keytag,'MULTIPLY'))
at_sea()
