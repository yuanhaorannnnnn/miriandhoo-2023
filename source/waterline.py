"""A layer of recent tide marks and partly wind-filled impressions. Follow
the beach contour, independent of cameras. In-memory trial first. The actual
elevations are from the inherited model, not a tide table or measurements.
"""
from pathlib import Path
import sys,hashlib,json,time
import bpy,numpy as np
from mathutils import Matrix
from prelude import Net,bsdf,src,wire
from tide_map import extract,coordinates
from on_plate import sha
from render import cli,device,frame_checked,renderopt
def apply_beach(png):
    obj=bpy.data.objects['Island / Beach and paths']
    me=obj.data
    assert not me.attributes.get('Along the beach')
    attr,values,curve=coordinates(*extract(obj))
    m=me.attributes.new('Along the beach',type='FLOAT_VECTOR',domain='POINT')
    m.data.foreach_set('vector',attr.ravel())
    me.update()
    assert values['active']>10000
    del attr
    sand=bpy.data.materials['Coral strand • wet and dry']
    img=bpy.data.images.load(str(png.resolve()),check_existing=False)
    img.colorspace_settings.name='Non-Color'
    img.pack();img.name='Footfalls • stirred coral sand'
    img.filepath_raw='//packed/'+png.name
    for file in img.packed_files:
        if not file.is_property_readonly('filepath'):file.filepath=img.filepath_raw
    assert list(img.size)==[8192,1728] and len(img.packed_files)==1
    p=bsdf(sand);g=Net(sand,-4021,-7892,9)
    s,r,on=g.split(g.attr('Along the beach','Vector'))
    pos=g.coord('Position');x,y,z=g.split(pos)
    # Exclude the previously curated dining apron and the interior.
    open_land=g.mul(g.map(on,.978,.999),g.map(x,-143.,-115.))
    open_land=g.mul(open_land,g.map(z,-.061,.081))
    open_land=g.mul(open_land,g.map(g.math('ABSOLUTE',r),4.83,4.04),name='Outside the gardens')
    wind=g.noise(pos,.31,3.49,.51,.23)
    drift=g.noise(g.xyz(g.mul(x,.47),g.mul(y,.47),g.mul(z,2.46)),1.,4.3,.578,.73)
    broken=g.noise(pos,3.71,5.24,.67,.77)
    grit=g.noise(pos,37.2,3.3,.57,.41)
    # Irregular traces of retreating swash. Elevation is in world metres.
    h=g.add(z,g.add(g.mad(drift,.249,-.1245),g.mad(broken,.094,-.047)))
    tide=g.map(h,.096,.413)
    damp=g.sub(1.,tide)
    def band(z0,width):
        return g.map(g.math('ABSOLUTE',g.sub(h,z0)),width,.0)
    lipid=g.map(broken,.314,.583)
    upper=g.mul(band(.492,.128),g.map(wind,.287,.609))
    wrack=g.mul(g.add(g.mul(band(.219,.069),.57),upper),g.mul(lipid,g.map(grit,.41,.712)))
    corr=g.noise(g.xyz(g.mul(s,.87),g.mul(r,4.22),g.mul(z,3.53)),1.,4.13,.64,.33)
    powder=g.mix((.771,.726,.651),(1.102,1.081,1.042),g.map(drift,.276,.66))
    shade=g.mix(powder,g.map(corr,.238,.727,.813,1.182),.882,'MULTIPLY')
    shade=g.mix(shade,(.593,.548,.533),damp,'MULTIPLY')
    shade=g.mix(shade,(.211,.129,.063),wrack,'MULTIPLY')
    # Two independent shifts along a 157-m strip. Gait, stride, spacing and
    # toe shape are fixed in the sand, not in screen coordinates.
    def stamp(u,v,amp,key):
        period=g.mul(u,1./52.4288)
        strip=g.math('MODULO',g.math('FLOOR',period),3.)
        orient=g.xyz(period,g.add(g.mad(strip,1/3,1/6),g.mul(v,1./11.0592)),0.)
        colour=g.tex(img,orient,key,'Cubic')
        A,B,C=g.split(colour)
        active=g.mul(g.map(g.math('ABSOLUTE',v),1.797,1.52),amp)
        return g.mul(g.sub(A,128/255.),active),g.mul(B,active),g.mul(C,active)
    path=g.add(s,g.mad(wind,.388,-.194))
    wav=g.noise(g.xyz(g.mul(s,.092),.681,.827),1.,2.73,.519,.089)
    r0=g.add(r,g.mad(wav,1.72,-.426))
    r1=g.add(r,g.mad(wav,-1.424,-1.797))
    low=stamp(g.add(path,1.951),r0,g.map(wind,.174,.642,.464,1.136),'Below the berm')
    high=stamp(g.add(path,48.447),r1,g.map(wind,.281,.728,.288,.838),'Above the berm')
    # A second pair of paths across the wider dry sand above the tideline.
    # Two local, metre-based directions follow the eastern cape and the
    # stretch of sand south of the villas. They do not use camera positions.
    def lane(lateral,along,start,end,name,fade,shift):
        between=g.mul(g.map(along,start,start+5.44),g.map(along,end,end-5.97))
        between=g.mul(between,g.map(z,1.41,1.63))
        sway=g.noise(g.xyz(g.mul(along,.124),shift,.42),1.,2.2,.56)
        across=g.add(lateral,g.mad(sway,1.45,-.725))
        inside=g.mul(between,g.map(g.math('ABSOLUTE',across),2.31,1.43))
        a=g.add(g.add(along,shift),g.mad(wind,.139,-.069))
        return inside,stamp(a,across,g.mul(between,g.map(wind,.247,.681,fade*.574,fade)),name)
    east_relative=g.add(g.sub(x,192.28),g.mad(y,.228,-4.104))
    a0,east=lane(east_relative,y,7.13,43.76,'Facing the channel',.985,15.74)
    heading=g.add(g.mul(x,.9778),g.mul(g.add(y,91.31),-.2096))
    lateral=g.add(g.mul(x,.2096),g.mul(g.add(y,91.31),.9778))
    a1,south=lane(lateral,heading,-25.14,26.5,'Under the dry leaves',.961,116.62)
    dry=g.add(a0,a1)
    # Mask each shore contribution before adding the upper paths, so the
    # tide field cannot be repeated far inland. Compress fine grains without
    # repainting the underlying sand albedo.
    tread,pressure,chips=[g.add(g.mul(open_land,g.add(j,k)),g.add(ea,so))for j,k,ea,so in zip(low,high,east,south)]
    arc=g.add(g.mul(corr,.0027),g.add(g.mul(wrack,.00194),g.mul(upper,.0034)))
    limits=g.new('Value','Shore strength').outputs[0];limits.default_value=1.
    mask=g.mul(open_land,limits,clamp=True)
    combined=g.mul(limits,g.add(dry,open_land),clamp=True)
    base=src(p.inputs['Base Color'])
    fresh=g.mix(base,shade,mask,'MULTIPLY','Moist carbonate and flecks')
    silk=g.mix((.859,.839,.795),(1.059,1.047,1.034),g.map(drift,.259,.697))
    fresh=g.mix(fresh,silk,g.mul(g.mul(dry,.613),limits),'MULTIPLY')
    fresh=g.mix(fresh,(.493,.428,.349),g.mul(pressure,limits),'MULTIPLY')
    wire(p,'Base Color',g.mix(fresh,(.27,.155,.089),g.mul(chips,limits),'MULTIPLY'))
    rough=src(p.inputs['Roughness'])
    moisture=g.mul(limits,g.add(g.mul(g.mul(damp,open_land),.453),g.mul(pressure,.146)))
    wire(p,'Roughness',g.mul(rough,g.sub(1.,moisture)))
    norm=src(p.inputs['Normal'])
    norm=g.bump(arc,1.,g.mul(mask,.756),norm,'Strand line')
    wire(p,'Normal',g.bump(tread,.046,g.mul(combined,.952),norm,'Steps and loose grains'))
    sand.node_tree.update_tag();bpy.context.view_layer.update()
    values.update(script=sha(Path(__file__)),coordinates=sha(Path(__file__).with_name('tide_map.py')),scan=sha(png),
                  generator=sha(Path(__file__).with_name('sand_marks.py')),palette='non-colour',strength=1.)
    return values,limits
def trial(master,plate,dest,marks):
    dest.mkdir(parents=True,exist_ok=False)
    plan=json.loads(plate.read_text());assert plan['master']==sha(master)
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    bpy.context.window.scene=bpy.data.scenes[plan['scene']]
    s=device();frame_checked(s,plan['frame'])
    sys.argv=['beach',str(master),str(dest),'still','--size','2880','--samples','96','--threshold','.013','--raw']
    a=cli();renderopt(s,a);r=s.render;r.use_motion_blur=False
    data,limits=apply_beach(marks)
    cfg=dict(master=plan['master'],plan=sha(plate),changes=data,frames=[])
    print('FORESHORE',data,flush=True)
    lens=bpy.data.cameras.new('Independent views')
    cam=bpy.data.objects.new('Eye level',lens);s.collection.objects.link(cam)
    lens.lens=plan['lens_mm'];lens.sensor_width=plan['sensor_mm']
    lens.sensor_fit='HORIZONTAL';lens.type='PERSP';lens.clip_start=.025;lens.clip_end=14500.;lens.dof.use_dof=False
    s.camera=cam
    for key in [14,15,13,16]:
        site=plan['sites'][key-1];cam.matrix_world=Matrix(site['matrix'])
        bpy.context.view_layer.update()
        f=dest/f'{key}.png'
        r.filepath=str(f)
        t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        assert s.frame_current==plan['frame'] and abs(s.view_settings.exposure-plan['exposure'])<.000001
        diff=max(abs(a-b)for u,w in zip(cam.matrix_world,site['matrix'])for a,b in zip(u,w))
        assert diff<.0001
        cfg['frames'].append(dict(id=key,elapsed=round(time.monotonic()-t,2),matrix_error=diff,sha256=sha(f)))
        (dest/'config.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=1)+'\n')
        print('SHORE',key,cfg['frames'][-1]['elapsed'],flush=True)
if __name__=='__main__':trial(*map(lambda p:Path(p).resolve(),sys.argv[1:5]))
