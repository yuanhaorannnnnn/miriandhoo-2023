"""Cook line. Finger recesses, dihedral ticks and turned handles."""
dialring=mat("Cooker / steel scale","787b7f",.254,.854,"c3c7bd",(6,19,272),.000041)
dialabs=mat("Cooker / rotary control","1f2021",.337,.112,"303536",(186,190,214),.000098)
burner_red=mat("Cooker / index","b73f22",.392)
burnerblue=mat("Cooker / pilot","2155ae",.322,emit=1.97)
def cooker_knob(x,k):
    B=T(x,-1.609,.819)@R(pi/2)
    lathe((0,0,0),[(.0,-.002),(.045,-.002),(.0455,.001),(.044,.004),(.016,.004),(.013,.009),(.0,.009)],dialring,42,B)
    lathe((0,0,0),[(0,.004),(.025,.004),(.032,.008),(.031,.037),(.029,.04),(.006,.041),(0,.041)],dialabs,40,B)
    for j in range(23):
        a=2*pi*j/23
        C=B@T(a=a)
        box((.031,0,.022),(.00198,.0027,.025),dialabs,C)
    for j in range(12):
        a=(j-5)*.399
        C=B@T(a=a)
        box((0,.038,.0041),(.00155,.0052,.0009),carbon,C)
    C=B@T(a=k)
    fillet(C,(0,0,.042),(.014,.056,.017),.006,dialabs)
    box((0,.014,.05064),(.003,.016,.00053),bonekey if 'bonekey' in globals() else plaster,C)
    cyl((.0,.039,.0046),.003,.0012,burner_red,14,B)
def burner_jets(x,k):
    for i in range(38):
        a=tau*i/38
        C=T(x,-1.154,.972,a)
        if k==1:
            lathe((.143,0,0),[(.004,.013),(.006,.021),(.003,.033),(.0005,.042+.009*sin(5*a))],burnerblue,7,C)
        cyl((.15,0,.014),.007,.021,carbon,10,C)
    lathe((x,-1.154,0),[(.128,.954),(.13,.979),(.158,.979),(.158,.955)],burner,74)
    lathe((x,-1.154,0),[(.234,.963),(.266,.957),(.269,.96),(.269,.965),(.254,.969),(.225,.968)],steel,64)
