"""Carved Roman caps at the north-beach timber frame. Native geometry."""
def beach_letters(origin):
    start(origin)
    def bar(x,y,x1,y1,w,w1=None):
        dx=x1-x;dy=y1-y;length=hypot(dx,dy);dx,dy=dx/length,dy/length
        a=(w1 or w)*.5;w*=.5
        pts=[(x-dy*w,y+dx*w),(x+dy*w,y-dx*w),(x1+dy*a,y1-dx*a),(x1-dy*a,y1+dx*a)]
        add([(u,v,t)for v in [-.024,.012]for u,t in pts],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],driftgold)
    def stem(x,a,b,w=.032):
        bar(x,a,x,b,w)
        for y,s in [(a,1),(b,-1)]:
            bar(x-.038,y+s*.004,x+.038,y+s*.004,.008)
            bar(x,y+s*.005,x,y+s*.021,w*1.704,w)
    z=1.968;h=2.206
    for x in [-.716,-.511]:
        bar(x,2.281,x+.106,z,.039,.028)
        bar(x+.101,z+.001,x+.208,2.28,.013,.015)
        bar(x-.044,2.277,x+.048,2.277,.009)
    bar(-.341,2.277,-.269,2.277,.009)
    stem(-.263,z,h,.035)
    for y,w,sign in [(z+.008,.148,1),(z+.126,.119,1),(h-.007,.141,-1)]:
        bar(-.266,y,-.266+w,y,.015)
        bar(-.264+w,y+.001,-.264+w,y+.047*sign,.008)
        if y==z+.126:bar(-.264+w,y,-.264+w,y-.034,.008)
    a=spline([(.064,0,h-.053),(.049,0,h-.017),(.014,0,h+.002),(-.035,0,h-.004),(-.063,0,h-.032),(-.057,0,h-.073),(-.004,0,h-.113),(.049,0,h-.144),(.062,0,h-.183),(.047,0,z+.017),(-.006,0,z-.002),(-.062,0,z+.019),(-.078,0,z+.047)],5)
    for i,(p,q) in enumerate(zip(a,a[1:])):
        wt=.012+.026*exp(-((i-29)/9.6)**2)
        bar(p.x,p.z,q.x,q.z,wt)
    stem(.196,z,h)
    bar(.095,h-.009,.294,h-.009,.018)
    for k in [.099,.292]:bar(k,h,k,h-.05,.009)
    stem(.351,z,h)
    stem(.452,z,h,.013)
    stem(.634,z,h,.014)
    bar(.449,h-.003,.632,z+.003,.011,.034)
    bar(.457,h-.004,.64,z+.003,.031,.016)
    finish("North beach / Carved capitals",.0014)
beach_letters(mark_origin)

