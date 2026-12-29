"""Cameras near measured stations along the same route as the Walk scene."""
path3=np.array(json.loads((ROOT/'calibration/path.json').read_text()),'d')
Q0=np.array(N.inverted(),'d')
route3=path3@Q0[:3,:3].T+Q0[:3,3]
stations=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(route3,axis=0),axis=1))]
def point_at(d,side=0.,eye=1.585):
    def at(s):return V([np.interp(s,stations,col)for col in route3.T])
    centre=at(d)
    axis=at(d+.478)-at(d-.478);axis.z=0;axis.normalize()
    return centre+side*V((-axis.y,axis.x,0))+V((0,0,eye))
