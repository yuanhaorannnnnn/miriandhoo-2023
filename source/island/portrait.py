"""Daylight and tray heading for photographic studies."""
def plate_heading(degrees):
    float_root.matrix_world=H@T(1.864,10.917,-.041,radians(degrees))
def look_for(name):
    if name in ('184','185','186','188','189','193','196','197','200','201','202','204','205','207'):return 'blue'
    if name in ('187','195','198','199'):return 'clouds'
    if name=='194':return 'lunch'

    if name in ('11','12','13','14','28','29','34','37','38','39','68','70','113','114','115','119','120','153','154','155','157','176','177','178'):return 'pass'
    if name in ('09','10','55','91','92','93','161'):return 'shade'
    if name in ('59','169'):return 'under'
    if name in ('71','72','73','81','82','104','105','108','111','142','146','151'):return 'early'
    if name in ('74','145','159'):return 'squall'
    if name in ('75',):return 'clouds'
    if name in ('76','69','116','118','156','147','148'):return 'lunch'
    if name in ('203','77','78','88','89','90','66','134','135','158'):return 'after'
    if name in ('83','133'):return 'dawn'
    if name in ('84','139','206'):return 'lights'
    if name=='79':return 'arrival'
    if name in ('80','138'):return 'rainbank'
    return 'noon'
def for_still(name):
    daylight_kind=weather(os.environ.get('LOOK',look_for(name)))
    if 'switch_lights' in globals():switch_lights(daylight_kind)
    plate_heading(-25.7 if name=='72' else 132.87)
    if name=='72':float_root.matrix_world=H@T(1.883,11.076,-.041,radians(-25.7))
    float_root.hide_render=False
    for child in float_root.children:child.hide_render=name not in ('71','72','73','81','82','104','105','151')
