def route(a):
    return [V(xy(*p)) for p in a]


def unit(a):
    return V((cos(a), sin(a)))


from beachplan import layout as pool_positions
courts=pool_positions()
beachanchors=[loc(u,v,1.813,a)@T(0,-d,0) for u,v,a,L,w,d in courts]

Z = 2.2
origin = V(xy(900, 77)) + unit(radians(EAST_ANGLE)) * (-2.8) + unit(radians(EAST_ANGLE+90)) * (-4.6)
E = [origin]
angles = [radians(EAST_ANGLE - 1.76183 * i) for i in range(14)]
for i in range(13):
    E.append(E[-1] + unit((angles[i] + angles[i + 1]) / 2) * (18.80326*S/.703))
landing = E[9].lerp(E[10], 0.046)
former_spine = spline(
    route(
        [
            (715, 262),
            (702, 270),
            (686, 274),
            (665, 278),
            (628, 284),
            (582, 292),
            (538, 299),
            (491, 305),
            (463, 305),
            (437, 304),
            (428, 289),
            (424, 269),
            (410, 261),
            (383, 261),
            (355, 263),
            (342, 268),
            (342, 281),
            (343, 294),
            (343, 303),
            (342, 309),
            (339, 309),
        ]
    ),
    9,
)
# South promenade follows the strip *south* of the three service-building rows.
spine=spline(route([
    (715,262),(702,270.8),(686,276.7),(665,282.9),(628,291.3),
    (582,299.7),(538,306.4),(491,312.1),(463,312.1),(437,308.3),
    (428,291.4),(424,270.6),(410,265.5),(383,264.2),(355,267.8),
    (339.8,270.3),(338.2,281),(340.1,294),(342.561,303),(342,309),(339,309)]),9)

# Stations taken on the 2406px aerial, rotated to the walking-plan coordinates.
# Six northwestern properties and nine southwestern ones, independent of the unverified plate sequence.
west_curve=[(1188,95),(1062,105),(896,130),(664,141),(560,155),(478,179),(391,212),(307,256),(231,311),(169,377),(118,448),(111,487),(137,532),(227,578),(317,610),(410,635),(504,652),(604,651),(692,641),(782,619),(870,583),(985,511),(1094,411),(1152,338)]
W = spline(route([(33.75+x*748/1344*1012.5/2406,33.75+(482+y*748/1344)*1012.5/2406) for x,y in west_curve]),9)
berth=W[18]
west_gates=[9*j for j in (*range(5,11),*range(12,21))]

def arclen(pts):
    return [0] + list(np.cumsum([(a - b).length for a, b in zip(pts, pts[1:])]))


def interp(pts, L, t):
    i = max(0, min(len(L) - 2, int(np.searchsorted(L, t) - 1)))
    return pts[i].lerp(pts[i + 1], (t - L[i]) / (L[i + 1] - L[i]))


walkpts = [
    H @ V((x, y, 0))
    for x, y in [
        (0.166, 4.51),
        (0.182, 5.87),
        (1.57, 6.357),
        (1.67, 7.68),
        (1.61, 9.372),
        (1.97, 9.55),
        (2.293, 9.174),
        (2.23, 7.68),
        (1.88, 6.283),
        (0.088, 5.884),
        (-0.459, 3.839),
        (-0.762, 3.749),
        (-1.858, 3.751),
        (-2.549, 3.598),
        (-2.793, 3.427),
        (-2.79, 0.669),
        (-2.8, -4.6),
    ]
]
walkpts += [N @ V((*p, Z)) for p in E[1:10] + [landing, spine[0]]]
walkpts += [
    N @ V((*(spine[0] + (spine[3] - spine[0]).normalized() * d), z))
    for d, z in [(1.98, 2.19), (2.32, 2.06), (2.66, 1.94), (3.04, 1.817)]
]
walkpts += [N @ V((*p, 1.817)) for p in spine[4:]]
walkpts += [K @ V((x,y,z)) for x,y,z in [(-8.942,3.061,-.164),(-8.782,3.05,-.169),(-8.655,3.039,.0)]]
walkpts += [K @ V((x, y, 0.0)) for x, y in [(-8.371, 3.09), (-4.07, 3.22), (-1.15, 3.23), (1.313, 3.24), (1.495, 3.727), (1.437,4.591), (1.017,5.226), (.961,5.422), (.961,5.578)]]
walkpts += [K @ V((x,y,z)) for x,y,z in [(.961,5.704,-.13),(.961,5.821,-.146),(-.564,6.045,-.146),(-2.529,6.093,-.146),(-3.156,6.587,-.146),(-3.213,7.348,-.146)]]
(base/'calibration/path.json').write_text(json.dumps([list(v) for v in walkpts]))
