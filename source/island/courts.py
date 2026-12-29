"""Exterior terrace variants. Pool widths below are clear lengths; common
depth across the plan is 1.8 m. Distinct from the water villa's pool.
"""
basin_templates={}
def court_pool(L,half,cy):
    start()
    short=L<5
    # Terrace, slot drain, two stone curbs and access at the end opposite the bench.
    deckwidth=min(half-.32,max(L/2+.78,3.21))
    yi=cy-.9;end=cy+.9
    n=round((yi-2.751-.208)/.138)
    length=(yi-2.751-.208)/n
    box((0,4.716,.174),(deckwidth*2+.126,4.161,.296),umber)
    for j in range(n):
        ya=2.751+(j+.5)*length
        count=1 if short else 4 if L>12 else 3
        x=-deckwidth
        for k in range(count):
            x2=-deckwidth+(k+1)*2*deckwidth/count
            if k+1<count:x2+=mill.uniform(-.473,.467)
            box(((x+x2)/2,ya,.344),(x2-x-.0037,length-.004,.06),deckwood[mill.randrange(4)])
            x=x2
    box((0,yi-.192,.044),(2*deckwidth+.061,.393,.617),coralstone)
    for j in range(n//2+1):
        x=deckwidth*(j/(n//2)-.5)*1.92
        box((x,yi-.259,.371),(.166,.009,.011),hardware if 'hardware' in globals() else carbon)
    # Actual clearance in metres. The basin sits in a recess in the site model.
    box((0,cy,-.791),(L+.461,2.207,.181),pooltile)
    box((0,end+.322,-.183),(L+.621,.058,1.049),coralstone)
    for y in (yi-.147,end+.147):
        box((0,y,-.198),(L+.574,.294,1.103),pooltile)
        box((0,y,.347),(L+.632,.295,.049),coralstone)
    for k in (-1,1):
        x=k*(L/2+.149)
        box((x,cy,-.204),(.298,2.079,1.107),pooltile)
        box((x,cy,.347),(.295,2.121,.049),coralstone)
    for j in range(4):
        box((-L*.5+.127+j*.233,cy,-.335-j*.099),(.242,1.799,.879-.198*j),coralstone)
    for k in np.arange(-L/2+.314,L/2,.313):
        box((k,cy,-.697),(.004,1.8,.002),slab)
    grid([[(x,y,.308) for x in [-L*.5,L*.5]] for y in (yi,end)],tpool)
    for sign in (-1,1):
        space=half-L*.5-.421
        x=sign*(L*.5+.268+space/2.)
        for j in range(3):
            box((x,cy-.583+.519*j,.248-.133*j),(space,.571,.251),coralstone)
            box((x,cy-.331+.519*j,.37-.133*j),(space,.043,.021),slab)
        if sign>0:continue
        # Pale bench, rolled cushions, kick panel and linen pillows.
        w0=min(.933,space*.775)
        x=-half+w0*.5+.241
        box((x,cy-.23,.298),(w0,3.478,.742),slab)
        box((x-w0*.5,cy-.24,.644),(.126,3.59,1.392),plaster)
        fillet(I,(x,cy-.231,.737),(w0*.873,3.254,.141),.062,seatpad)
        for off in [-1.38,-.908,.296,.761]:
            fillet(T(x-.258*w0,cy+off,.996,.04)@R(.167,'Y'),(0,0,0),(.147,.441,.459),.07,aloe if abs(off)>.891 else flax)
    x1=-L*.5+.143
    pipe(spline([(x1,yi-.371,.379),(x1,yi-.271,.896),(x1,yi-.134,1.004),(x1,yi+.236,.761),(x1,yi+.478,.149)],8),.0187,steel,n=11)
    cyl((x1,yi-.368,.383),.041,.018,zinc)
    if not short:
        for x in (-1.122,1.085):
            cyl((x,4.663,.653),.412,.538,weave)
            cyl((x,4.663,.923),.427,.052,walnut)
        # A continuous central apron between the two roof bays
        box((0,-1.867,.141),(1.103,10.119,.297),slab)
        for j in [-1,1]:
            box((j*.372,-1.827,2.074),(.112,10.168,3.842),woodwrap)
        for k in np.arange(-6.711,3.165,.254):
            box((0,k,4.386),(1.293,.126,.117),nearlyblack if 'nearlyblack' in globals() else walnut)
    return finish('Terrace / '+str(L)+' m plunge pool')
def install_court(i,B):
    _,_,_,L,hw,cy=courts[i]
    tag=f'Court {i+1:02d}'
    c=oldgroup('10')
    if L not in basin_templates:basin_templates[L]=court_pool(L,hw,cy)
    pool=relative_copy(basin_templates[L],B,c,tag+' / Coping and plunge pool')
    pool['Pool plan length']=L;pool['Pool plan width']=1.8
    pool['Court half width']=hw;pool['Water centre']=cy
    pool['Index is internal']=True
    if L<5.:
        for proto in beachprotos:
            relative_copy(proto,B,c,tag+' / '+proto.name[8:])
    else:
        centre=4.431 if L>12 else 3.206
        for j in [-1,1]:
            A=B@T(j*centre,0,0)
            for proto in beachprotos:
                X=A@Matrix.Diagonal((1.001 if L>12 else .739,1.,1.,1.))
                if 'Pair on the deck' in proto.name:X=A@T(-.584,.053,.0,-.019)
                relative_copy(proto,X,c,tag+(' west / ' if j<0 else ' east / ')+proto.name[8:])

