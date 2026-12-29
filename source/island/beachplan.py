"""Centres of the visibly lit court pools, not hotel room numbers.
Coordinates on the 1,080 px chart obtained by rotating and scaling brochure p.6.
The concealed first southern pool, the three wide bays, small/large allocation and
door positions are approximate. An exterior court need not be a sellable key.
"""
from math import radians,atan2,pi,cos,sin
north=[
 (399.9,198.2),(413.,199.),(427.,201.4),(439.9,200.9),(454.3,204.9),(467.4,208.),
 (481.4,211.),(494.6,211.8),(507.8,215.2),(521.4,215.9),(534.4,215.3),(546.9,214.6),
 (560.1,214.5),(573.,213.),(585.7,207.3),(597.8,202.3),(610.8,199.),(623.4,196.3),
 (636.1,193.6),(649.4,193.),(662.,191.),(674.9,188.4),(688.1,187.),(700.9,182.3),(723.4,177.4)]
south=[
 (451.,342.9),(474.7,344.5),(488.,346.8),(501.1,347.),(513.5,345.9),(525.7,342.5),
 (538.,341.4),(550.6,341.),(563.8,339.8),(576.4,339.4),(589.3,338.5),(602.,338.9),
 (613.9,337.8),(626.9,334.5),(638.9,330.4),(658.9,323.8)]
def layout():
    arr=[]
    for j,seq in enumerate((north,south)):
        for idx,(u0,v0) in enumerate(seq):
            left=seq[max(0,idx-2)];right=seq[min(idx+2,len(seq)-1)]
            a=atan2(left[1]-right[1],right[0]-left[0])+pi*j
            k=len(arr)
            # A subpixel spacing correction keeps the coping clear of the curved neighbour.
            u0+={36:-.21,37:.235}.get(k,0.)
            if k==40:a=pi+.514
            length=16.15 if k==24 else 9.10 if k in (25,40) else 3.1 if k in (0,1,3,5,8,11,26,36,38) else 3.9
            bay=8.998 if k==24 else 6.58 if k in (25,40) else 4.236
            offset=8.124 if k in (24,25,40) else 7.978
            arr.append((u0,v0,a,length,bay,offset))
    return arr

