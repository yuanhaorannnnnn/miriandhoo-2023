"""Read and compare a rebuilt scene and exactly six renders. No Blender writes.
No argument: check the archived input hashes, the seven current releases and the record.
With the rebuild directory: check the fresh pass and write a new report there.
"""
from pathlib import Path
import argparse,datetime,json,hashlib
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
p=here.parent
out=p/'成品'
stored=here/'verification.json'
# Historical shooting state, independent of the filename and image comparison.
photographs=[(149,436),(71,761),(74,986),(265,1364),(229,1668),(207,2113)]
def sha(x):
    with x.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(x):return json.loads(x.read_text())
def matches(root,file):
    n=0
    for line in file.read_text().splitlines():
        code,name=line.split('  ',1)
        filename=root/name
        assert filename.is_file() and not filename.is_symlink() and sha(filename)==code,name
        n+=1
    return n
def outputs():
    files=sorted(out.glob('*.png'))
    assert len(files)==6 and [int(q.name[:2])for q in files]==[1,2,3,4,5,6]
    assert all(f.is_file() and not f.is_symlink() for f in files+[out/'Miriandhoo.blend'])
    return files
def check_print(root,k,image):
    camera,frame=photographs[k]
    raw=root/'prints'/f'{camera}.png'
    with Image.open(raw)as sample,Image.open(image)as reference:
        assert sample.mode==reference.mode=='RGB' and sample.size==reference.size and max(sample.size)==3840
        assert sample.info['Camera'].split()[0]==str(camera) and int(sample.info['Frame'])==frame
        assert int(sample.info['cycles.ViewLayer.samples'])==168
        original=np.asarray(reference)
        test=np.asarray(sample)
        diff=np.abs(original.astype('i2')-test)
        peak=int(diff.max())
        mae=float(diff.mean())
        result=dict(file=image.name,sha256=sha(image),camera=camera,frame=frame,
            stage='release' if camera==229 else 'initial',size=list(reference.size),
            rgb_sha256=hashlib.sha256(original.tobytes()).hexdigest(),
            rerender_rgb_sha256=hashlib.sha256(test.tobytes()).hexdigest(),
            different_pixels=int(np.count_nonzero(diff.max(axis=2))),mae=round(mae,8),peak=peak)
        print(image.name,'absolute mean',round(mae,6),'peak',peak,flush=True)
        return result
def compare(root,inputs):
    checks=root/'checks'
    work=root/'work'
    assert (work/'manifest.sha256').read_text().strip()==sha(here/'inputs.sha256')+'  take/source/inputs.sha256'
    stages={}
    for row in (work/'generated.sha256').read_text().splitlines():
        key,name=row.split('  ',1)
        stages[name]=key
    assert set(stages)=={'../master/Miriandhoo.blend','../island/Miriandhoo.blend','../island/canopy.blend','.work/island.blend','.work/platter.npz'}
    refit=read(work/'canopy.json')
    vessels=read(work/'island.json')
    assert refit['production_sha256']==stages['../island/Miriandhoo.blend']
    assert refit['editable_sha256']==vessels['source']==stages['../island/canopy.blend']
    assert vessels['master']==sha(work/'island.blend')==stages['.work/island.blend']
    assert sha(work/'platter.npz')==read(here/'calibration/carving.json')['cache']==stages['.work/platter.npz']
    plan=here/'calibration/timeline.json'
    assert sha(work/'timeline.json')==sha(plan)
    fields=0
    for line in (here/'calibration/sea.sha256').read_text().splitlines():
        code,name=line.split('  ',1)
        assert sha(work/Path(name).relative_to('.work'))==code
        fields+=1
    assert fields==9
    reference=read(checks/'reference/inspection.json')
    rebuilt=read(checks/'rebuilt/inspection.json')
    fingerprint=read(checks/'fingerprint.json')
    master=sha(root/'Miriandhoo.blend')
    delivered=sha(out/'Miriandhoo.blend')
    assert reference.pop('master_sha256')==delivered==fingerprint['published']
    assert rebuilt.pop('master_sha256')==master==fingerprint['rebuilt']
    assert reference==rebuilt and not any(rebuilt['auxiliary'].values())
    assert not any(item['differences']for item in fingerprint['items'].values())
    options=read(checks/'settings.json')
    assert options['original']==options['rebuild']and not options['differences']
    for file in ['projection.json','native-keys.json']:
        assert sha(checks/'reference'/file)==sha(checks/'rebuilt'/file)
    revision=read(work/'revision.json')
    assert revision['master']==sha(work/'Miriandhoo.blend') and revision['initial']==sha(work/'Initial.blend')
    edit=read(checks/'edit.json')
    assert not edit['failures'] and edit['frames']==1814
    lights=read(checks/'light.json')
    assert lights['master']==master and lights['stills']==303
    walking=read(root/'clearance.json')
    assert not (walking['feet']or walking['body']or walking['large_step'])
    assert walking['centres']==9166 and walking['sections']==226
    eyes=read(checks/'eye.json')
    assert eyes['master']==master and eyes['walk_frames']==12587 and len(eyes['probes'])==3
    assert all(v['inside']==0 for v in eyes['probes'])
    supports=read(checks/'supports.json')
    assert supports['master']==master and supports['measurements']['all_clear']and supports['measurements']['axial_support']
    holds=read(checks/'grips.json')
    assert len(supports['measurements']['points'])==12
    assert holds['master']==master and len(holds['handles'])==4 and all(not h['intersections'] for h in holds['handles'])
    flowers=read(checks/'flowers.json')
    assert flowers['master']==master and len(flowers['flowers'])==15 and all(v['contacts']for v in flowers['flowers'])
    images=[check_print(root,k,f)for k,f in enumerate(outputs())]
    return dict(measured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        blender=rebuilt['bpy'],input_files=inputs,manifest=sha(here/'inputs.sha256'),
        start='empty scene',supplied_scene_files=0,generated={
            'layout':stages['../master/Miriandhoo.blend'],'architecture':refit['production_sha256'],
            'canopy':refit['editable_sha256'],'island':vessels['master'],'platter':stages['.work/platter.npz']},
        stages={'initial':revision['initial'],'adjusted':revision['master'],'release':master},
        delivered=delivered,identical_file=master==delivered,measured_fields_match=True,
        geometry=rebuilt['geometry'],packed_images=len(rebuilt['images']),external=rebuilt['auxiliary'],
        data=fingerprint['items'],settings=options['rebuild'],timeline=sha(plan),generated_sea_fields=fields,
        preview=dict(first=16198,last=16437,fps=24),exposure_states=lights['unique_states'],
        walk={k:walking[k] for k in ('route_m','centres','floor_probes','body_probes','feet','body','large_step')},
        clearance_digest=sha(root/'clearance.json'),walk_frames=eyes['walk_frames'],min_margin_m=min(x['minimum_margin_m']for x in eyes['probes']),
        plate_contact_points=len(supports['measurements']['points']),
        render=dict(samples=168,threshold=.0105,seed=231223,unit='8 bit RGB, absolute channel errors',photos=images),
        comparison_files={n:sha(checks/n)for n in ('eye.json','edit.json','light.json','reference/native-keys.json','rebuilt/native-keys.json','supports.json','grips.json','flowers.json')},
        checks={n:sha(here/n) for n in ['check_release.py','inspect.sh','verify.py']})
def main():
    if not __debug__:raise SystemExit('Run without -O')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',nargs='?',type=Path)
    args=cli.parse_args()
    inputs=matches(p,here/'inputs.sha256')
    names=[line.split('  ',1)[1] for line in (here/'inputs.sha256').read_text().splitlines()]
    assert 'source/layout/make.py' in names and 'references/sky2.hdr' in names
    assert all('.blend' not in n.lower() and not n.lower().endswith('.npz') for n in names)
    if args.folder is None:
        receipt=read(stored)
        assert receipt['start']=='empty scene' and receipt['supplied_scene_files']==0
        assert receipt['generated']['platter']==read(here/'calibration/carving.json')['cache']
        assert receipt['input_files']==inputs and receipt['manifest']==sha(here/'inputs.sha256')
        assert receipt['delivered']==sha(out/'Miriandhoo.blend')
        assert all(sha(here/name)==value for name,value in receipt['checks'].items())
        assert receipt['measured_fields_match'] and len(receipt['render']['photos'])==6
        for group in receipt['data'].values():
            assert group['digest']==group['second'] and not group['differences']
        if any(t['peak']>1 for t in receipt['render']['photos']):
            print('WARNING: strict RGB rerender comparison exceeded one level. See verification.json.')

        for f,t in zip(outputs(),receipt['render']['photos']):
            assert f.name==t['file'] and sha(f)==t['sha256']
        print('Verified archived inputs, validation code and 7 delivered files.')
        return
    root=args.folder.resolve(strict=True)
    report=compare(root,inputs)
    with (root/'verification.json').open('x') as f:f.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if any(x['peak']>1 for x in report['render']['photos']):raise SystemExit('Check image differences above one level')
    print('Full comparison passed',root/'verification.json')
if __name__=='__main__':main()
