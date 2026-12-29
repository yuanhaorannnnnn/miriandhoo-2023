def cycle_values(key,period,phase):
    key.slider_min=-1.;key.slider_max=1.
    count=18
    step=period/count
    for q in range(count+1):
        key.value=cos(tau*q/count-phase)
        key.keyframe_insert('value',frame=1+step*q)
    fc=key.id_data.animation_data.action.fcurves.find(key.path_from_id('value'))
    for q,p in enumerate(fc.keyframe_points):
        z=sin(tau*q/count-phase)*tau/count/3
        p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='FREE'
        p.handle_left=(p.co.x-step/3,p.co.y+z)
        p.handle_right=(p.co.x+step/3,p.co.y-z)
    fc.modifiers.new('CYCLES')
    fc.update()
