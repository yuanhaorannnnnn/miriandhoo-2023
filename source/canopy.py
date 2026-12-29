"""Match the lower western light in the outdoor dining photograph.
Scale made-up fill by fixture purpose. Anchor all sun-referring sky layers
to the same azimuth. Native illumination cues at lunch only."""
def afternoon(azimuth,altitude,strength,balance):
    K=O('Hawker / Teak table 02').matrix_world.inverted()
    targets=[]
    for o in D.objects:
        if o.type!='LIGHT' or o.data.type!='AREA' or o.data.animation_data:continue
        x,y,z=K@o.matrix_world.translation
        if not(abs(x)<12 and -7<y<11 and o.data.energy>6):continue
        factor=.24 if y>4 or x<-7 else .67 if y>0 else .427
        watts=o.data.energy
        for f,energy in [(1,watts),(1481,watts*(1.+(factor-1.)*balance)),(1706,watts),(2501,watts)]:
            o.data.energy=energy;o.data.keyframe_insert('energy',frame=f)
        linear(o.data,constant=True);targets.append(o.name)
    assert len(targets)==11,targets
    a=s.world.node_tree.animation_data.action
    n=s.world.node_tree.nodes
    r,b=map(radians,(azimuth,altitude))
    direction=V((cos(r)*cos(b),sin(r)*cos(b),sin(b)))
    tilt=direction.to_track_quat('Z','Y').to_euler()
    def patch(act,path,vals):
        changed=0
        for f in act.fcurves:
            if f.data_path!=path:continue
            for v in f.keyframe_points:
                if 1481<=v.co.x<1706:v.co.y=vals[f.array_index];changed+=1
            f.update()
        assert changed,(act.name,path)
    def node(tag,k,v):patch(a,n[tag].inputs[k].path_from_id('default_value'),v)
    sun=O('Sun')
    patch(sun.animation_data.action,'rotation_euler',tuple(tilt))
    for path,p in [('energy',(strength,)),('angle',(.0099,)),('color',(1.,.904,.786))]:
        patch(sun.data.animation_data.action,path,p)
    node('Solar axis',1,tuple(direction))
    node('Last light direction',1,(cos(r),sin(r),.0))
    node('Atmosphere','Strength',(.503,))
    node('Bearing','Rotation',(0,0,radians(-34.10156)-r))
    node('Solar direction for the sky',0,tuple(direction))
    print('INFO western light',azimuth,altitude,strength,len(targets),flush=True)
afternoon(-103.32,41.47,9.62,.73)
