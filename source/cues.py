"""Compose lighting and event channels at the far end of the same timeline.
Do not bake transforms. Leave daylight Walk and all still presets intact."""
import collections
def extend_controls():
    counts=collections.Counter();baseline=[]
    root=O('146 • Floating breakfast')
    bird=O('Hawker / The crossing')
    wok=O('Hawker / A moment at the wok')
    ignitor=M('Hawker / Hot oil, vapour and ignition').node_tree
    torch=O('Hawker / Light on utensils').data
    def action(o):return o.animation_data.action
    # Separate the old preview's absolute motion and the Walk adjustment.
    ignore={action(walk),action(walk.camera),action(O('December • moving')),action(O('December • moving').data)}
    def write(fc,pts,kind,typ='CONSTANT'):
        if not pts:return
        p=fc.keyframe_points
        for f,v in pts:
            assert f>15087,(fc.data_path,f)
            k=p.insert(int(f),v,options={'FAST'})
            k.interpolation=typ
        fc.update()
        counts[kind]+=1
    def snapshot(fc):
        return [fc.evaluate(t)for t in (1,155,436,761,986,1287,1364,1551,1600,1668,1950,2113,2155,2501,6700,15087)]
    def lamp(fc):
        vals=[(c['begin'],fc.evaluate(c['ref']))for c in cuts]
        if len(fc.keyframe_points)==84:
            # The candle already has animated lights. Repeat the breathing
            # intensity at two-frame intervals while it is nearby.
            c=byname['candle']
            for f in range(c['begin']+2,c['finish']+1,2):
                vals.append((f,fc.evaluate(2029+(f-c['centre']))))
        vals.sort()
        vals=[v for j,v in enumerate(vals) if not j or vals[j-1][1]!=v[1]]
        write(fc,vals,'lighting')
    def event(fc,name,original,low,high):
        c=byname[name];pivot=c['event']
        vis=fc.data_path.startswith('hide')
        # A frozen marker on each side keeps all older key ranges exactly as made.
        before=fc.evaluate(15087)
        vals=[(FIRST-1,before)]
        if vis:
            vals.extend([(pivot+low-original,0.),(pivot+high-original+1,1.)])
        else:
            vals.extend([(pivot+t-original,fc.evaluate(t)) for t in range(low-1,high+2)])
        write(fc,vals,name,'CONSTANT' if vis else 'LINEAR')
    for act in list(D.actions):
        if act in ignore or not act.users:continue
        for fc in act.fcurves:
            if fc.modifiers:continue
            start0,end0=map(round,fc.range())
            if act==action(root):continue
            ref=snapshot(fc)
            if act==action(bird):
                event(fc,'look',1287,1261,1314)
            elif act in (action(wok),action(torch)):
                event(fc,'wok',1600,1570,1630)
            elif act==action(ignitor):
                event(fc,'wok',1600,1570,1630)
            elif end0==2501 and fc.keyframe_points[0].interpolation=='CONSTANT':
                lamp(fc)
            elif 'Current aloft' in fc.data_path or 'Scud • seconds' in fc.data_path:
                n=byname['weather']['centre']-986 if 'Current aloft' in fc.data_path else FIRST-1
                write(fc,[(FIRST-5,fc.evaluate(FIRST-5)),(FIRST-1,fc.evaluate(FIRST-1-n)),(LAST+1,fc.evaluate(LAST+1-n))],'atmosphere','LINEAR')
            elif act.name.startswith('146 / Shoal'):
                # Fish go past the floor pane; no forced reset while visible.
                write(fc,[(FIRST-2,fc.evaluate(15087))]+[(FIRST+k,fc.evaluate(k+1)) for k in range(0,LAST-FIRST+13,10)],'shoal','LINEAR')
            elif fc.extrapolation!='LINEAR':
                print('REVIEW curve',act.name,fc.data_path,start0,end0,flush=True)
            now=snapshot(fc)
            if max(abs(x-y)for x,y in zip(now,ref))>.00018:baseline.append([act.name,fc.data_path,max(abs(x-y)for x,y in zip(now,ref))])
    assert not baseline,baseline[:8]
    # Use the same height as the freeboard study. The basket moves as a unit
    # with a small pitch and roll relative to the moving water surface.
    c=byname['breakfast']
    old=action(root)
    for fc in old.fcurves:
        fc.keyframe_points[-1].interpolation='CONSTANT'
    motion=range(c['begin'],c['finish']+1)
    for f in motion:
        t=(f-FIRST)/24.
        x=1.864+.019*sin(t*1.016)+.0032*cos(1.876*t)
        y=10.497+.012*cos(t*1.178)+.0031*sin(3.517*t)
        z=-.128+.0029*sin(5.61*t+.226)+.0012*cos(8.26*t)
        theta=radians(132.87+1.241*sin(t*.69)+.168*sin(t*1.3))
        root.matrix_world=H@T(x,y,z,theta)@R(.00573*sin(t*4.28))@R(.00754*cos(t*4.72),'Y')
        for k in ('location','rotation_euler'):root.keyframe_insert(k,frame=f)
    for fc in old.fcurves:
        for pt in fc.keyframe_points:
            if pt.co.x>=FIRST:pt.interpolation='LINEAR'
        fc.update()
    assert counts['lighting']>870 and counts['atmosphere']==2 and counts['look']==9 and counts['wok']==7,counts
    print('INFO recall cues',dict(counts),'old exposure and light states unchanged',flush=True)
extend_controls()
