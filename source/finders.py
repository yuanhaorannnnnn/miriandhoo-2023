"""Widescreen alternatives for the cuts, kept as native photo viewpoints."""
use('V  /  Standing and sitting')
def finders():
    K=O('Hawker / Teak table 02').matrix_world.copy()
    Dine=O('Beach table / Satay').matrix_world@T(0,0,-.004)
    def correct(i,p,q):
        o=shot(i);o.location=H@V(p);dst=H@V(q)
        o.rotation_euler=(dst-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.dof.focus_distance=(dst-o.location).length
    # Leave the crown of the square-section rail above the refracted shoe
    # throughout the travelling shot, including at its closest approach.
    correct(208,(-1.571,10.176,.909),(-.332,11.446,.241))
    shot(208).data.lens=44.45
    # The next ladder was visible edge-on beyond the corner in #286. Step back.
    correct(286,(-2.78,10.612,1.434),(3.39,10.022,.614))
    preview('287 Wind over lunch',K,(13.268,7.612,1.237),(13.021,16.837,2.318),22.3,76,focus=10.51,fstop=7.11)
    preview('288 Moving shade',K,(13.268,7.612,1.237),(12.646,16.004,4.528),23.5,76,focus=8.358,fstop=7.11)
    preview('289 Under the white umbrella',K,(13.268,7.612,1.237),(12.64,17.098,1.158),31,76,focus=10.529,fstop=8.3)
    preview('290 After the rain',K,(13.286,7.626,1.329),(12.712,17.963,.816),38,138,focus=11.,fstop=8.71)
    preview('291 Sunrise at the tray',H,(1.072,9.373,.507),(1.899,10.656,.318),32.4,72,focus=1.486,fstop=9.12)
    preview('292 Over breakfast',H,(1.062,9.379,.479),(1.938,10.621,.366),29.3,72,focus=1.54,fstop=9.74)
    preview('293 Toward the window',H,(3.108,11.381,.577),(1.751,10.482,.392),30.72,71,focus=1.436,fstop=6.91)
    preview('294 Taste',H,(2.767,10.966,.288),(1.865,10.376,.063),47.1,71,focus=.923,fstop=8.31)
    preview('295 Before going indoors',H,(-1.428,9.977,1.127),(-.397,11.381,.119),35,74,fstop=7.13)
    preview('296 Quiet',H,(1.861,3.713,1.035),(1.41,10.377,.831),42,74,focus=8.95,fstop=8.24)
    preview('297 Five more minutes',H,(1.854,3.613,1.054),(.735,10.485,.747),34,135,focus=7.3,fstop=5.3)
    preview('298 Curtains',H,(1.936,3.595,1.091),(.718,11.938,.733),35,207,focus=8.2,fstop=7.3)
    preview('299 Tea for two',Dine,(.713,.464,.246),(.157,.254,.093),52,157,focus=.548,fstop=7.5)
    preview('300 Between us',Dine,(.739,.253,.327),(-.184,.012,.109),52,157,focus=1.04,fstop=7.5)
finders()
