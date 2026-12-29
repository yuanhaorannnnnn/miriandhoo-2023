"""Brief timed flare above the open cook line, procedural participating media.
Native node/visibility curves survive reopening and arbitrary viewpoint changes.
"""
from math import sin,cos,pi
from mathutils import Matrix
import bpy

def put(scene,basis,events):
    coll=bpy.data.collections.new('Hawker  /  Brief flare at the pass')
    scene.collection.children.link(coll)
    m=bpy.data.materials.new('Hawker / Hot oil, vapour and ignition')
    m.use_nodes=True
    m.cycles.volume_step_rate=.224
    tree=m.node_tree
    tree.nodes.clear()
    def N(kind,x,y,*inputs):
        a=tree.nodes.new('ShaderNode'+kind)
        a.location=(x,y)
        for key,val in inputs:a.inputs[key].default_value=val
        return a
    def set_input(dest,v):
        if hasattr(v,'bl_idname'):tree.links.new(v,dest)
        else:dest.default_value=v
    def vec(op,l,r,x,y):
        n=N('VectorMath',x,y)
        n.operation=op
        set_input(n.inputs[0],l)
        if r is not None:set_input(n.inputs['Scale'] if op=='SCALE' else n.inputs[1],r)
        return n.outputs['Value' if op in ('LENGTH','DISTANCE','DOT_PRODUCT') else 'Vector']
    def calc(op,x,y,a,b):
        n=N('Math',x,y);n.operation=op
        set_input(n.inputs[0],a);set_input(n.inputs[1],b)
        return n.outputs[0]
    def ramp(v,pair,x,y):
        n=N('ValToRGB',x,y);r=n.color_ramp;r.interpolation='EASE'
        set_input(n.inputs[0],v)
        for i,(pos,col) in enumerate(pair):
            e=r.elements[i] if i<2 else r.elements.new(pos)
            e.position=pos;e.color=(*col,1.) if isinstance(col,tuple) else (col,col,col,1.)
        return n.outputs[0]
    def tex(v,s,x,y,d,rough=.63):
        n=N('TexNoise',x,y,('Scale',s),('Detail',d),('Roughness',rough),('Distortion',.19))
        set_input(n.inputs[0],v)
        return n
    xyz=N('TexCoord',-3220,470).outputs['Object']
    p=N('SeparateXYZ',-2950,-530);set_input(p.inputs[0],xyz)
    up=p.outputs[2]
    drift=N('VectorMath',-2890,950);drift.operation='ADD'
    set_input(drift.inputs[0],xyz)
    for fr in (1,2501):
        t=(fr-events[0][1])/24.
        drift.inputs[1].default_value=(.051*t,-.006*t,-.942*t)
        drift.inputs[1].keyframe_insert('default_value',frame=fr)
    flow=drift.outputs[0]
    eddy=tex(flow,5.7,-2640,930,3.3)
    shear=vec('SUBTRACT',eddy.outputs['Color'],(.5,.5,.5),-2340,900)
    lean=vec('SCALE',shear,calc('MULTIPLY_ADD',-2410,280,up,.282),-2060,794)
    lean.node.inputs['Scale'].links[0].from_node.inputs[2].default_value=.111
    warp=vec('ADD',xyz,lean,-1840,482)
    radial=vec('LENGTH',vec('MULTIPLY',warp,(1.0,1.07,0),-1600,411),None,-1365,417)
    wav=vec('ADD',flow,vec('SCALE',shear,.097,-2013,1024),-1810,1009)
    fine=tex(vec('MULTIPLY',wav,(1.,1.,.515),-1640,1100),9.7,-1424,1145,4.2)
    # Broken off-axis sheets of flame, narrowing and cooling in the updraft.
    distance=calc('ADD',-950,136,radial,calc('MULTIPLY',-1263,66,up,.147))
    core=ramp(distance,[(.027,.0),(.209,0.),(.077,.06),(.126,.29),(.147,1.),(.155,.91),(.169,.164)],-638,59)
    wick=ramp(fine.outputs[0],[(.367,0.),(.684,.0),(.49,.005),(.542,.091),(.561,.33),(.575,1.),(.591,.05),(.615,.01)],-824,725)
    height=ramp(up,[(-.0,0.),(.583,0.),(.075,.67),(.156,.72),(.31,.56),(.46,.242)],-1143,-376)
    mix=calc('MULTIPLY',-246,461,core,wick)
    mix=calc('MULTIPLY',0,340,mix,height)
    shade=ramp(mix,[(0.,(1.,.181,.006)),(.82,(1.,.849,.316)),(.127,(1.,.278,.008)),(.44,(1.,.532,.047))],231,622)
    power=N('Value',317,143);power.name='Ignition'
    quick=calc('MULTIPLY',601,226,power.outputs[0],mix)
    smoke=ramp(fine.outputs[0],[(.42,0.),(.77,.12),(.535,.21),(.644,.97)],-493,-592)
    grey=calc('MULTIPLY',-195,-560,smoke,core)
    grey=calc('MULTIPLY',71,-489,grey,height)
    volume=N('VolumePrincipled',857,310,('Density Attribute',''),('Color Attribute',''),('Color',(.64,.67,.72,1)),('Anisotropy',.193))
    set_input(volume.inputs['Emission Strength'],quick)
    set_input(volume.inputs['Emission Color'],shade)
    set_input(volume.inputs['Density'],calc('MULTIPLY',588,-608,grey,1.75))
    set_input(N('OutputMaterial',1194,239).inputs['Volume'],volume.outputs[0])
    obpart=bpy.data.meshes.new('Volume / suspended oil vapour')
    obpart.from_pydata([(x,y,z)for z in (-.004,.599) for x,y in [(-.287,-.287),(.287,-.287),(.287,.287),(-.287,.287)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    obpart.materials.append(m)
    ob=bpy.data.objects.new('Hawker / A moment at the wok',obpart)
    coll.objects.link(ob)
    ob.matrix_world=basis@Matrix.Translation((4.893,-1.154,1.084))
    ob.visible_diffuse=False; ob.visible_shadow=False;ob.visible_glossy=True
    ld=bpy.data.lights.new('Hawker / Light from the burner','POINT')
    ld.color=(1.,.337,.067);ld.shadow_soft_size=.126
    light=bpy.data.objects.new('Hawker / Light on utensils',ld)
    coll.objects.link(light);light.matrix_world=basis@Matrix.Translation((4.893,-1.154,1.274))
    light.visible_glossy=False
    def pulse(f,u):
        power.outputs[0].default_value=151.*u
        power.outputs[0].keyframe_insert('default_value',frame=f)
        ld.energy=9.8*u
        ld.keyframe_insert('energy',frame=f)
    def state(f,hidden):
        for attr in ('hide_render','hide_viewport'):
            setattr(ob,attr,hidden);ob.keyframe_insert(attr,frame=f)
    pulse(1,0.);state(1,True)
    for start,ctr,end in events:
        state(start,False);state(end+1,True)
        pulse(start-1,0.)
        for i in range(start,end+1):
            u=(i-ctr)
            t=(.003+.997*(.5+.5*cos(pi*min(1,abs(u/19))))**1.81)*(.971+.154*sin(.97*u)+.088*sin(1.543*u))
            pulse(i,t)
        pulse(end+1,.0)
    for host in (tree,ld,ob):
        for c in host.animation_data.action.fcurves:
            for k in c.keyframe_points:k.interpolation='CONSTANT' if host==ob else 'LINEAR'
            c.update()
    return ob
