"""The pool, from the dry cap to the submerged steps.
The original clear opening and water surface are retained. The old five white
submerged strips are replaced with actual tile returns and a thin sheet of water.
"""
def shell_stone(name,dark,mid,pale,r=.39,pits=.53):
    m=basic(name,mid,r)
    n=Net(m,-1840,660,6);p=bsdf(m);co=n.tc()
    t=n.noise(co,3.91,6.1,.583,.225)
    pores=n.noise(co,177,3.49,.733,.327)
    etch=n.map(pores,.27,.165)
    freckles=n.noise(co,49.5,4.21,.718,.46)
    cut=n.mul(n.map(freckles,.38,.221),n.map(t,.7,.2))
    field=n.add(n.mul(pores,.486),n.mul(t,.514))
    alb=n.ramp(field,[(.195,dark),(.464,mid),(.769,pale)],'Shell aggregate')
    chalk=n.mix(alb,(.281,.283,.239),n.mul(cut,.62),'MULTIPLY')
    wire(p,'Base Color',n.mix(chalk,(.167,.138,.094),n.mul(etch,pits),'MULTIPLY'))
    wire(p,'Roughness',n.map(field,.313,.68,r+.111,r-.072))
    wire(p,'Normal',n.bump(pores,.00036,.394,n.bump(freckles,.00027,.372)))
    return m
def change_shell():
    use('V  /  Shoes at the waterline')
    primer=basic('Pool • cast lining behind porcelain','7caaa9',.69)
    base=M('White-cast cement • trowelled')
    ivory=shell_stone('Rim • lime and shell','b5b2a4','eee9d9','fffdf0',.382)
    dry=shell_stone('Dry coping • fine aggregate','bcbfc4','ebeced','ffffff',.436)
    tread=shell_stone('Steps • honed ivory','958b77','d6cdb8','e8e4d4',.47,.61)
    shade=shell_stone('Steps • back cut','7f796e','bdb6a5','e4e2d7',.51)
    porcelain=shell_stone('Tile • turquoise glaze','45838b','599ba1','6ab3ba',.186)
    film=M('Infinity • pool')
    t=Net(film,-1180,-4930,6)
    # One refractive interface per ray. Direct diffuse and shadow rays see the same
    # transmission colour at the coping and floor. Light losses grow along path.
    wire(t.nodes['Refraction BSDF'],'Color',(.49,.908,.942))
    wire(t.nodes['Transparent BSDF'],'Color',(.784,.938,.951))
    # The exterior enamel is seen directly over the edge only in low views.
    sill=basic("Pool • enamelled nosing","fcf1d7",.263)
    by=Net(sill,-760,600,4)
    p=bsdf(sill)
    wire(p,'Coat Weight',.291)
    wire(p,'Coat Roughness',.231)
    wire(p,'Normal',by.bump(by.noise(by.tc(),8.94,5.1,.612,.218),.00131,.363))
    grout=basic("Pool • eggshell joint",'a3b2a9',.764)
    well=M('Aquamarine • shadow')
    p=bsdf(well)
    gn=Net(well,830,-560,4)
    wire(p,'Base Color',gn.mix(src(p.inputs[0]),(.69,.988,1.05),1,'MULTIPLY'))
    for mat in [tread,porcelain]:
        p=bsdf(mat)
        wire(p,'Base Color',bed_light(mat,True,src(p.inputs[0]),.393))
    cx=3.53;cy=11.168
    start(H)
    box((cx,cy,-1.184),(8.714,2.037,.177),base)
    box((3.6215,10.227,-.568),(8.533,.206,1.076),base)
    box((3.6215,10.237,-.014),(8.533,.222,.032),dry)
    box((-.7605,11.055,-.55985),(.231,2.252,1.12),dry)
    box((7.791,cy,-.543),(.172,2.042,1.125),dry)
    box((cx,12.113,-.587),(8.35,.217,1.084),primer)
    # Thin porcelain extends below the overflow. Leave headroom for the skim layer.
    box((cx,12.033,-.045),(8.349,.366,.027),sill)
    box((cx,12.225,-.154),(8.35,.019,.244),M('Tempered • neutral tint'))
    # Thin roll over the edge. No duplicated horizontal bottom to cancel refraction.
    rows=[[(x,y,z) for x in (-.64495,7.70495)]for y,z in [
          (11.9879,-.023),(12.109,-.0247),(12.194,-.027),(12.221,-.0277),
          (12.232,-.034),(12.2355,-.048),(12.236,-.086),(12.2362,-.193)]]
    grid(rows,film,True)
    box((cx,cy,-1.090),(8.35,1.64,.024),grout)
    for j in range(4):
        x=-.4815+j*.327;z=-.188-j*.218
        box((x,cy,(z-1.122)/2),(.3262,1.621,1.089+z),shade)
        for k in range(3):
            y=10.356+(k+.5)*.541
            box((x,y,z-.0165),(.3263,.5397,.033),tread)
            # Very shallow slip stops in two sawn grooves.
            for off in (.136,.1425):box((x+off,y,z+.000145),(.0022,.538,.00052),shade)
    for i in range(24):
        span=8.35/24
        x=-.645+(i+.5)*span
        for j in range(5):
            y=10.348+(j+.5)*.328
            if x>.708:box((x,y,-1.074),(span-.002,.326,.012),well)
            elif i==3:box((.695,y,-1.074),(.061,.326,.012),well)
        for j in range(4):
            z=-.06-(j+.5)*.253
            box((x,11.9962,z),(span-.00145,.0166,.2518),porcelain)
            box((x,10.3396,z),(span-.00145,.0166,.2518),porcelain)
    for x in (.269,2.425,4.732,7.093):
        rod((x,10.348,-.334),(x,10.372,-.334),.071,M('Brushed stainless'),32)
        rod((x,10.372,-.334),(x,10.378,-.334),.051,M('Vitreous porcelain'),32)
    o=finish('V • pool shell model')
    for other in list(D.objects):
        if ' / Infinity • submerged' in other.name:
            replace_mesh(other,o.data)
            for md in other.modifiers:
                if md.type=='BEVEL':md.width=.00115;md.segments=3
    drop(o)
change_shell()
