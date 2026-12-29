"""Indian Ocean twilight. Three cloud altitudes in the same world as the water.
The sun has dipped below the open horizon. The last narrow gap, high thin ice
and the near leaden cloud shelf are continuous in world directions.
"""
def blue_gap(tc,sep,solar,cloud,band,mulcol):
    def c(op,a,b,x,y):return comp(op,a,b,x,y)
    def layers(bottom,upper,m,x,y):
        n=mulcol(bottom,upper,x,y,1.,'MIX')
        link(m,n,0)
        return n
    def product(a,b,x,y):return mulcol(a,b,x,y)
    def addcolour(a,b,x,y,a0=1):return mulcol(a,b,x,y,a0,'ADD')
    f=c('MULTIPLY',(sep,2),1.83,-2709,-7600)
    low=c('MULTIPLY',(sep,2),5.71,-2709,-7901)
    reach=c('POWER',c('MAXIMUM',(solar,'Value'),0.,-2604,-8471),3.4,-2400,-8371)
    # Cooler zenith beyond the low sun. Softer northern part of the broken cloud.
    grey=band(f,[(.0,(.81,.81,.85)),(.113,(1.561,1.43,1.19)),(.40,(2.32,2.21,1.96)),(1.,(1.23,1.41,1.73))],-2184,-7484)
    zenith=band(f,[(.0,(1.78,1.251,.74)),(.118,(1.479,.906,.447)),(.287,(1.966,1.675,1.237)),(.446,(.594,.662,.717)),(.767,(.095,.143,.217)),(1.,(.062,.083,.115))],-2194,-7881)
    gradient=layers(grey,zenith,reach,-1733,-7464)
    # Thin high fibres at a small angle to the lower bank.
    vane=cloud(-8664,3.937,.33,.513,.79,1.637)
    flake=cloud(-9314,2.211,.166,.407,4.947,1.912)
    high=band(vane,[(.28,.03),(.57,.698),(.718,.81)],-1330,-8610)
    silver=band(flake,[(.232,(.51,.606,.759)),(.61,(1.17,1.13,1.054)),(.722,(1.78,1.644,1.489))],-1281,-9081)
    base=layers(gradient,product(gradient,silver,-999,-8337),high,-722,-7717)
    # A firelit slit, fading to grey beyond the azimuth of the afterglow.
    strip=band(low,[(.0,(1.41,.47,.084)),(.04,(11.17,1.65,.017)),(.114,(22.14,5.493,.066)),(.23,(14.93,5.681,.235)),(.389,(4.891,2.741,.428)),(.712,(.761,.561,.286)),(1.,(.012,.016,.025))],-1631,-8064)
    ardour=c('MULTIPLY_ADD',reach,.709,-1456,-8363);ardour.inputs[2].default_value=.291
    rays=product(strip,ardour,-1138,-8033)
    clear=addcolour(base,rays,-337,-7804)
    # Mid-level broken bank. The lower edge has two independent distortion scales.
    cold=cloud(-9894,1.68,.143,.76,7.123,2.287)
    fringe=cloud(-10534,6.65,.209,.947,3.254,2.484)
    valley=c('ADD',c('MULTIPLY',cold,.76,-1586,-9866),c('MULTIPLY',fringe,.24,-1563,-10355),-1330,-9851)
    rag=c('SUBTRACT',valley,.5,-1034,-9862)
    jagged=c('ADD',low,c('MULTIPLY',rag,1.678,-761,-9754),-495,-9258)
    boundary=band(jagged,[(.119,0.),(.236,.064),(.318,1.),(.712,.978),(.918,.416),(1.,.0)],-241,-9464)
    thick=band(valley,[(.301,.236),(.47,.895),(.593,.975),(.769,1.)],-992,-10210)
    shadow=c('MULTIPLY',thick,boundary,-15,-9255)
    lowcolour=band(valley,[(.283,(.776,.666,.601)),(.43,(.379,.318,.296)),(.538,(.202,.201,.216)),(.662,(.091,.117,.146))],-680,-10464)
    # Bright edges where a little sunlight reaches the vapor.
    catching=band(jagged,[(0.,.0),(.171,.047),(.233,.184),(.28,.043),(.391,.012),(.819,.113),(1.,.0)],-282,-10314)
    lip=addcolour(lowcolour,product(catching,rays,-42,-10154),246,-9754)
    # Ragged overcast shelf west of the main pool. Its silhouette and colour
    # both change with elevation. The view from the candle is further south.
    soft=cloud(-12262,1.32,.266,.772,12.433,3.02)
    torn=cloud(-12919,5.75,.329,.627,4.162,2.041)
    fine=cloud(-13521,18.78,.267,.573,2.693,1.416)
    masses=c('ADD',c('MULTIPLY',soft,.666,-1505,-12221),c('ADD',c('MULTIPLY',torn,.241,-1493,-12877),c('MULTIPLY',fine,.093,-1513,-13481),-1288,-13004),-1054,-12538)
    upper0=c('ADD',f,c('MULTIPLY',c('SUBTRACT',masses,.5,-868,-12646),.689,-646,-12633),-401,-12635)
    cloudbank=band(upper0,[(.083,.0),(.17,.985),(.321,.939),(.537,.72),(.599,.119),(.734,.0)],-174,-12482)
    d=c('POWER',reach,3.81,-173,-13851)
    volume=c('MULTIPLY',cloudbank,c('SUBTRACT',1.,c('MULTIPLY',d,.943,1,-13983),192,-13697),483,-12883)
    inky=band(masses,[(.276,(.71,.693,.668)),(.474,(.414,.437,.493)),(.537,(.233,.262,.293)),(.687,(.093,.123,.147))],-192,-13108)
    edges=band(upper0,[(.054,1.),(.124,.917),(.24,.035),(.556,.301),(.637,.677),(.822,.009)],94,-12225)
    illumination=addcolour(inky,product(edges,product(base,reach,349,-12412),564,-12205),820,-12442,.816)
    overcast=layers(clear,illumination,volume,1175,-8156)
    sea_cloud=layers(overcast,lip,shadow,1487,-7995)
    # Detached cumulus on the distant horizon; large-scale ridges with scalloped edges.
    puffs=cloud(-11152,2.498,.075,.961,11.712,1.75)
    wisps=cloud(-11733,6.72,.112,.743,12.961,1.99)
    micro=c('ADD',c('MULTIPLY',puffs,.821,-1559,-11139),c('MULTIPLY',wisps,.179,-1576,-11651),-1328,-11262)
    silhouette=c('SUBTRACT',micro,c('MULTIPLY',low,2.263,-1059,-11690),-798,-11146)
    mask=band(silhouette,[(.169,.0),(.183,.545),(.197,.981),(.642,1.)],-501,-11068)
    crest=band(silhouette,[(.164,(7.91,2.733,.387)),(.187,(3.11,1.486,.501)),(.22,(.486,.412,.37)),(.346,(.181,.185,.211)),(.694,(.073,.091,.108))],-475,-11568)
    final=layers(sea_cloud,crest,mask,892,-8380)
    # Separate broad sky luminance from the grazing reflection on the deep ocean.
    return final
