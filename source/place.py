"""A pair of covers at right angles, as indicated by the blue and teak chairs.
The paper has thickness. Support it from beneath, retaining the surface datum
used by the ceramic dishes, then settle the feet of the caddy on the timber."""
def service_poses():
    for i in range(1,18):
        m=O('Hawker / Tableware '+str(i).zfill(2)).data
        q=verts_of(m)
        n=(len(q)-3588)//2
        assert n in (3411,4431)
        if i==17:
            B=T(11.133,18.288,-.177,-.057)
            old=np.array(B.inverted(),'d')
            local=q@old[:3,:3].T+old[:3,3]
            # Move the first setting northward, then turn the second cover toward the
            # blue armchair. Salt, pepper and utensils move to the far corner.
            local[:n,1]+=.109
            local[n:n*2,:2]=np.stack((local[n:n*2,1]+.111,-local[n:n*2,0]-.066),-1)
            local[n*2:,:2]*=-1;local[n*2:,0]+=.199
            q[:]=local@np.array(B,'d')[:3,:3].T+np.array(B,'d')[:3,3]
        for j in (0,n):
            q[j:j+4,2]-=.00103
        q[n*2:,2]-=.000974
        m.vertices.foreach_set('co',q.ravel());m.update()
service_poses()
use('V  /  Standing and sitting')
def take():
    p=shot(76)
    o=preview('226 Shadow of a palm',K,(13.268,7.612,1.237),(13.0,18.172,1.828),26.76,76,focus=11.685,fstop=8.8)
    o.rotation_euler=(p.matrix_world.to_3x3()@R(.0027).to_3x3()@R(.01391,'Z').to_3x3()).to_euler()
    o['Print ratio']=.75
    o=preview('227 Blue chair',K,(-9.831,10.811,1.162),(-3.094,4.216,1.314),38.5,34,focus=6.68,fstop=9.6)
    o=preview('228 One glance up',Dine,(-.847,.065,.497),(.395,1.448,.301),28.,34,focus=1.563,fstop=9.)
    o=preview('229 Shadow slips away',Dine,(1.324,.416,.533),(-.029,.096,.119),52.,157,focus=1.29,fstop=12.1)
    o=preview('230 The open side',K,(11.211,17.153,1.019),(10.116,22.611,1.38),31,76,focus=3.343,fstop=12.3)
    o=preview('231 Cold enamel',Dine,(.663,.506,.259),(.172,.224,.066),65,157,focus=.594,fstop=12.1)
take()
