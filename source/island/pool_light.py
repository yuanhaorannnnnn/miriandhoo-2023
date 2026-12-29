"""Refracted light ribbons over the submerged sand and ceramic basins.
A low-frequency travelling distortion field focuses two cellular lobes. This
simulates the short-scale caustic pattern without relying on a view-dependent decal.
"""
def refracted_light(feeder,coordinates,scale,strength,rolling=True,alpha=None):
    def vmath(op,pos,first=None,second=None,const=None):
        o=node('VectorMath',*pos)
        o.operation=op
        if first:link(first,o,0,'Object' if first==coordinates else 0)
        if second:link(second,o,1)
        if const is not None:o.inputs[1].default_value=const
        return o
    shift=vmath('ADD',(-1550,-1041),coordinates)
    for frame in [1,2400]:
        shift.inputs[1].default_value=(-.026*(frame-1)/24,.061*(frame-1)/24,.037*(frame-1)/24)
        shift.inputs[1].keyframe_insert("default_value",frame=frame)
    n0=node("TexNoise",-1367,-851,Scale=1.44*scale,Detail=2.182,Distortion=.61,Roughness=.457)
    link(shift,n0,0)
    scaled=vmath('MULTIPLY',(-1131,-855),const=(.861/scale,.938/scale,.138/scale));link(n0,scaled,0,1)
    field=vmath('ADD',(-897,-937),shift,scaled)
    mask=node('Math',-271,-864);mask.operation="ADD"
    for i in range(2):
        stripe=node('TexVoronoi',-686,-791-i*357)
        stripe.feature="DISTANCE_TO_EDGE"
        stripe.inputs['Scale'].default_value=scale*(.896 if i==0 else 1.186)
        stripe.inputs['Randomness'].default_value=.761
        link(field,stripe,0)
        mapcurve(stripe,mask,i,[(0.,.964 if not i else .754),(.074 if not i else .048,.246)],-472,-791-i*357)
    mod=node('MixRGB',-91,353);mod.blend_type='MULTIPLY'
    link(feeder,mod,1);link(mask,mod,2)
    mod.inputs[0].default_value=strength
    if alpha is not None:
        mapcurve(alpha,mod,0,[(.051,strength),(.831,0.)],-292,-569,'Alpha')
    link(mod,bs,0)
    return mod

