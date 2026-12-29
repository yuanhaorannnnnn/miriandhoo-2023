"""Surface study for the single satay plate. Changing these shader inputs
affects no other table. The legacy 'Grilled chicken' slot is retained to
avoid breaking assignments. The newer colour, fibre and marinade are guided
by the menu's beef skewers photographed in 2024. All positions in metres.
"""
import bpy
from pathlib import Path
import hashlib,json,sys,time
from prelude import Net,bsdf,wire,src
from plate_pose import dish,vertices,apply,sha
from inserts import carved
from render import cli,device,frame_checked,renderopt

items=['Grilled chicken','Peanut sauce','Banana leaf','Chive tips','Bamboo / fire-blackened grip']
def surface(style):
    assert style in ['amber','smoke']
    roast=style=='smoke'
    used={}
    def allow(title):
        m=bpy.data.materials[title]
        assert m.users==1 and m in list(dish().data.materials)
        rack=Net(m,-4680,-8260,rows=7)
        old=bsdf(m)
        assert not m.node_tree.animation_data
        used[title]=len(m.node_tree.nodes)
        return old,rack,rack.tc()
    # Across and along the stick, averaged over the four local directions.
    # The last, oblique, skewer purposely has a bias at a different angle.
    p,g,pos=allow(items[0])
    old=src(p.inputs[0])
    frame=g.attr('Coal and lime','Vector')
    mark,edge,piece=g.split(frame)
    along=g.vd(pos,(-.385,.917,-.106));across=g.vd(pos,(.922,.387,.0))
    depth=g.vd(pos,(-.041,.098,.995))
    b=g.xyz(along,across,depth)
    grain=g.noise(g.vx(b,(142.,1332.,1643.)),1.,3.13,.576,.737,'Sliced fibres')
    fold=g.noise(g.vx(b,(98.,348.,295.)),1.,4.471,.654,.516,'Folded edge')
    salt=g.noise(pos,2384.,2.12,.52,.217,'Toasted sugar')
    spices=g.noise(g.vx(b,(579.,502.,391.)),1.,3.03,.566,.422,'Paste on the cut')
    spot=g.noise(pos,162.7,4.84,.598,.533,'Skin on the hot side')
    blend=g.add(g.mul(grain,.258),g.add(g.mul(fold,.355),g.mul(spices,.387)))
    blend=g.mad(piece,.067,g.sub(blend,.0335))
    # Keep the lighter patches of pounded spice against the brown fibres.
    base=g.ramp(blend,[(.157,'47251b'),(.307,'6a3521'),(.409,'855035'),
        (.512,'a46842'),(.576,'b77e52'),(.641,'d59f64'),(.726,'e6bd84'),(.848,'ffe5b5')],name='Spices and browned beef')
    deep=g.map(g.add(g.mul(spot,.664),g.mul(spices,.336)),.554,.693)
    ash=g.map(g.add(mark,g.mad(spices,.393,-.196)),.321,.626)
    char=g.math('MAXIMUM',g.mul(deep,.865),ash)
    c=g.mix(base,g.mix('201514','4a271b',g.map(salt,.35,.684)),char)
    c=g.mix(c,'e4b278',g.mul(g.map(spices,.654,.757),.638))
    wire(p,0,g.mix(old,c,.837 if roast else .621,'MIX','Glaze on satay'))
    oil=g.map(g.add(g.mul(fold,.39),g.mul(spot,.61)),.358,.652)
    wire(p,'Roughness',g.add(g.map(grain,.297,.705,.281,.473),g.mul(char,.118)))
    wire(p,'Coat Weight',g.mul(g.map(oil,0,1,.573,.093),g.map(char,0,1,1.,.312)))
    wire(p,'Coat Roughness',g.map(spices,.241,.792,.119,.316))
    wire(p,'Subsurface Weight',.119 if roast else .091)
    wire(p,'Subsurface Scale',.00126)
    ripple=g.bump(fold,.001276,.884,name='Shoulders')
    ripple=g.bump(spices,.000774,.739,ripple,'Char and spice paste')
    ripple=g.bump(grain,.000621,.87,ripple,'Torn edges')
    wire(p,'Normal',g.bump(salt,.000129,.686,ripple,'Last of the salt'))
    # Glossy peanut paste, slightly broken emulsion, not a clear liquid.
    p,g,pos=allow(items[1])
    nut=g.noise(pos,587.,4.42,.661,.87,'Crushed peanut')
    pulp=g.noise(pos,1280.,3.433,.548,.434,'Fines')
    pool=g.noise(pos,158.,3.82,.605,.965,'Oil around the rim')
    seeds=g.map(g.add(g.mul(nut,.73),g.mul(pulp,.27)),.545,.636)
    c=g.ramp(g.add(g.mul(pool,.346),g.mul(nut,.654)),[(.241,'673111'),(.444,'843d17'),(.55,'ab5523'),(.686,'e28434')],name='Ground spice')
    c=g.mix(c,'ebb665',g.mul(seeds,.734))
    c=g.mix(c,'45190e',g.map(pulp,.682,.861))
    wire(p,0,c)
    wire(p,'Roughness',g.map(seeds,.0,1.,.18,.448))
    wire(p,'Coat Weight',g.map(pool,.219,.753,.87,.34))
    wire(p,'Normal',g.bump(pulp,.000226,.63,g.bump(nut,.00114,.847,g.bump(pool,.00098,.69))))
    # Low relief on the cut leaf, and a less graphic transition between
    # each raised vein and the leaf membrane under the skewers.
    for label in items[2:4]:
        p,g,pos=allow(label)
        u=g.vd(pos,(-.498,.867,.0));v=g.vd(pos,(.867,.498,0.))
        loc=g.xyz(u,v,.0)
        veins=g.noise(g.vx(loc,(1192.,34.,1.)),1.,2.2,.626,.351)
        bruises=g.noise(pos,93.,4.46,.56,.39)
        color=g.mix('214021','62783a',g.map(g.add(g.mul(bruises,.667),g.mul(veins,.333)),.279,.72))
        if label==items[3]:color=g.mix(color,'41592b',.305)
        wire(p,0,color)
        wire(p,'Normal',g.bump(veins,.000146,.488))
        wire(p,'Roughness',g.map(bruises,.2,.74,.267,.417))
        wire(p,'Coat Weight',.316)
    p,g,pos=allow(items[4])
    along=g.vd(pos,(-.405,.915,.0));across=g.vd(pos,(.915,.405,.0))
    rinds=g.noise(g.xyz(g.mul(along,194.),g.mul(across,1781.),g.vd(pos,(0.,0.,1481.))),1.,3.27,.627,.732)
    dark=g.noise(pos,104.,3.36,.53,.251)
    char=g.map(g.add(g.mul(rinds,.582),g.mul(dark,.418)),.302,.654)
    color=g.mix('211a15','724226',char)
    wire(p,0,g.mix(src(p.inputs[0]),color,.634))
    wire(p,'Normal',g.bump(rinds,.000418,.735))
    for key in list(used):
        m=bpy.data.materials[key]
        used[key]=[used[key],len(m.node_tree.nodes)]
        assert used[key][1]>used[key][0] and all(k.is_valid for k in m.node_tree.links)
        m.node_tree.update_tag()
    bpy.context.view_layer.update()
    return dict(style=style,script=sha(Path(__file__)),materials=used,library=sha(Path(__file__).with_name('prelude.py')))

def accept(folder):
    path=folder/'grill.json'
    if not path.exists():return None
    proposal=json.loads(path.read_text())
    record=surface(proposal['style'])
    assert record==proposal
    return dict(**record,config=sha(path))

def trial(master,pose,dest,styles,preview):
    dest.mkdir(exist_ok=False,parents=True)
    cfg=json.loads(pose.read_text())
    identity=sha(master)
    for name in styles:
        bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
        bpy.context.window.scene=next(q for q in bpy.data.scenes if q.name.startswith('Stills'))
        s=device() if not preview else bpy.context.scene
        s.frame_set(1668);bpy.context.view_layer.update()
        first,food=carved(pose.parent,vertices(dish()),cfg)
        geo=apply(dish(),first,cfg)
        surf=surface(name)
        (dest/(name+'.json')).write_text(json.dumps(surf,indent=1,ensure_ascii=False)+'\n')
        report=dict(source=identity,pose=sha(pose),mesh=geo,recipe=surf,frames=[])
        print('SURFACE',name,geo,surf,flush=True)
        if preview:continue
        frame_checked(s,1668)
        sys.argv=['grill',str(master),str(dest),'still','--size','2240','--samples','96','--threshold','.013']
        renderopt(s,cli());r=s.render
        for i in [225,229]:
            cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(str(i)+' '))
            s.camera=cam
            assert int(cam['Print frame'])==s.frame_current==1668
            ratio=cam['Print ratio'];assert ratio>1.
            r.resolution_x=2240;r.resolution_y=round(2240/ratio)
            path=dest/(str(i)+'-'+name+'.png');r.filepath=str(path)
            clock=time.monotonic()
            bpy.ops.render.render(write_still=True)
            shot=dict(camera=cam.name,frame=s.frame_current,ev=s.view_settings.exposure,file=path.name,
                elapsed=round(time.monotonic()-clock,3),sha256=sha(path))
            print('RENDERED',i,name,shot['elapsed'],flush=True)
            report['frames'].append(shot)
            (dest/(name+'-exposures.json')).write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':
    early,plate,directory=map(lambda p:Path(p).resolve(),sys.argv[1:4])
    styles=[k for k in sys.argv[4:] if k!='--check']
    assert styles
    trial(early,plate,directory,styles,'--check'in sys.argv)
