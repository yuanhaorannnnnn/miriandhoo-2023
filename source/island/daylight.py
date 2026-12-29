"""A single sun, with adjustable height and direction. Degrees in world XY."""
group("Soft daylight  /  Light fittings")
def sun_at(azimuth,elevation,power,sky,exposure):
    az,alt=radians(azimuth),radians(elevation)
    solar=V((cos(az)*cos(alt),sin(az)*cos(alt),sin(alt)))
    sun.rotation_euler=solar.to_track_quat("Z","Y").to_euler()
    sun.data.energy=power
    sun.data.angle=.014
    sun.data.color=(1,.937,.891)
    world=s.world.node_tree
    next(n for n in world.nodes if n.type=='MAPPING').inputs["Rotation"].default_value[2]=radians(-34.10156)-az
    next(n for n in world.nodes if n.type=='BACKGROUND').inputs["Strength"].default_value=sky
    s.view_settings.exposure=exposure
def doorstep():
    start(H)
    for x in (-3.921,-1.636):
        box((x,1.141,1.968),(.145,.217,.043),walnut)
        box((x,1.035,1.963),(.131,.087,.044),carbon)
        box((x,1.023,1.941),(.114,.044,.005),cove)
        q=lamp((x,1.003,1.908),4.72,.049,H,(1,.775,.462),'SPOT')
        q.data.spot_size=1.62;q.data.spot_blend=.673
        q.rotation_euler=(H.to_3x3()@V((0,.451,-1))).to_track_quat('-Z','Y').to_euler()
    # The open door projects into the entry vestibule.
    B=T(-3.297,2.224,1.096)@R(pi/2,'Y')
    for x in (-3.295,-3.386):
        box((x,2.227,1.094),(.029,.152,.301),steel)
        box((x,2.227,1.15),(.031,.128,.137),carbon)
    cyl((0,0,0),.046,.217,steel,24,B)
    rod((-.012,-.113,.104),(-.012,.021,.104),.0135,silver,14,B)
    for z in [.28,1.199,2.22]:
        cyl((-3.392,1.372,z),.018,.138,silver)
    C=T(-2.126,1.218,1.189)
    box((0,0,0),(.162,.087,.289),walnut,C)
    box((0,-.039,0),(.134,.023,.249),carbon,C)
    for z in (.058,-.058):
        cyl((0,0,0),.027,.014,zinc,26,C@T(0,-.053,z)@R(pi/2))
    finish("146 / Door reader, hinges, courtesy light",.0016)
    softbox(H,(-3.102,-.65,2.243),(-3.301,1.225,1.342),2.47,1.056,46,(.854,.912,1))
    softbox(H,(-2.736,3.272,2.361),(-3.592,2.172,1.022),1.037,1.055,17,(1,.747,.52))
doorstep()
defaultlight=(-83.7,41.86,6.64,.698,-.11)
sun_at(*defaultlight)
if 'sunpaths' in args:
    for num,configuration in enumerate([defaultlight,(-39.7,36,8.1,.681,-.186),(-93.41,40.5,6.957,.612,-.106),(-136,39.5,7.217,.667,-.086)]):
        sun_at(*configuration)
        os.environ["TAG"]="test"+str(num)
        render([x for x in args if x.isnumeric()])
    args=[]
