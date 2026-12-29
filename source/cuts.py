"""A day in fragments. 24 frames/s, one moving camera, no fake push-ins.
Displacements in metres on three local axes. Pan, tilt and roll in degrees.
The aperture is a real lens value. All dimensions remain editable."""
# cut, take length, view, sound, travel (right, toward, up), pivot,
# fraction of target lock, pan, tilt, roll, f-stop, brief description.
treatment=[
 ('wake',    126,238,'room',(.044,.083,.063),7.82,.42,-.13,1.22,.074,4.9,'睁开眼'),
 ('glass',    56,251,'room',(.039,.019,-.006),.291,.695,-.34,-.19,-.16,11.3,'窗边的光'),
 ('turn',     74,149,'room',(-.311,.182,.042),4.6,.514,.71,-.27,.08,8.8,'刚离开的床'),
 ('breakfast',99,104,'pool',(-.186,.117,-.044),1.922,.581,.21,-.261,.23,7.6,'漂着的两杯咖啡'),
 ('ladder',   82,283,'ladder',(.072,.406,.041),1.946,.226,.13,-3.377,-.27,10.2,'海就在脚下'),
 ('weather', 144, 74,'rain',(-.094,.096,.013),5.332,.261,-.259,.861,.089,10.6,'远处在下雨'),
 ('rail',     65,208,'rainclose',(.124,.058,-.043),1.839,.788,-.231,-.467,.079,6.7,'风过扶手'),
 ('inside',   75,296,'shelter',(-.084,-.089,-.035),7.868,.41,.36,-.053,.16,7.5,'等雨停'),
 ('out',      67,278,'door',(-.337,-.711,.0),5.671,.736,.111,.177,-.333,7.3,'再回头看一眼'),
 ('bridge',   98,279,'pier',(.081,2.874,.017),17.13,.178,-2.19,-.427,.241,9.5,'脚下的木头'),
 ('walk',     85,265,'grove',(.059,2.554,-.023),6.62,.155,.994,-.402,-.21,8.1,'走进树荫'),
 ('flower',   51,273,'leaf',(.074,.065,.02),.872,.653,.389,-.813,.113,5.1,'路旁'),
 ('arrival',  74,271,'porch',(-.12,1.657,-.017),7.15,.118,-1.22,-.273,.177,8.9,'海风又吹过来'),
 ('pass',     64, 34,'pass',(.481,.173,-.038),8.67,.611,.739,.077,.0,8.7,'从外面进来'),
 ('wok',      61, 13,'wok',(-.172,.053,.037),1.721,.71,.41,-.691,-.083,7.35,'锅里的一声响'),
 ('satay',    45,225,'dish',(-.052,.017,.011),.342,.763,.641,.43,-.136,12.5,'刚端上桌'),
 ('table',   118,299,'table',(.0,.0,.0),.547,.0,.0,.0,.0,7.8,'你坐在对面'),
 ('look',    139,289,'sand',(.052,.016,.017),10.21,.02,.04,.137,.326,8.6,'一只黑鸟'),
 ('candle',   87,134,'candle',(-.068,.049,.018),.77,.79,-.623,-.271,.131,6.8,'两只瓶子'),
 ('return',   75,205,'return',(.141,-1.519,.012),17.6,.317,.613,.41,-.149,8.6,'灯亮了'),
 ('blue',    129,298,'quiet',(.062,-.119,-.048),7.28,.39,-.336,-.751,.031,6.2,'天黑之前')
]
FIRST=16001
def records():
    cuts=[];fr=FIRST
    for flag,Nf,num,amb,travel,pivot,lock,pan,tilt,roll,stop,label in treatment:
        cam=shot(num)
        # Keep room, pool and the last swim in the same light.
        ref={'turn':1062,'ladder':1062}.get(flag,int(cam['Print frame']))
        if flag=='turn':ref=1061
        target=fr+(Nf-1)//2
        event=target if flag!='look' else fr+round(.652*(Nf-1))
        cuts.append(dict(name=flag,begin=fr,finish=fr+Nf-1,centre=target,event=event,
                       seconds=Nf/24,camera=num,ref=ref,sound=amb,caption=label,
                       travel=travel,pivot=pivot,lock=lock,pan=pan,tilt=tilt,roll=roll,stop=stop))
        fr+=Nf
    return cuts
cuts=records();LAST=cuts[-1]['finish']
byname={take['name']:take for take in cuts}
print('INFO editorial length',FIRST,LAST,(LAST-FIRST+1)/24,flush=True)
