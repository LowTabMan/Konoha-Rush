"""Verify the frozen animation, player, attached sheets and evidence. Python standard library only."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile
import os

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT/path).read_bytes()
def data(path):
    return json.loads(read(path).decode('utf-8-sig'))
def sha(blob):
    return hashlib.sha256(blob).hexdigest()
def packed_sha(blob):
    return sha(len(blob).to_bytes(8,'little')+blob)

def glb(path):
    body=read(path)
    magic,version,length,n,tag=struct.unpack_from('<4sIII4s',body)
    assert (magic,version,length,tag)==(b'glTF',2,len(body),b'JSON'),path
    model=json.loads(body[20:20+n])
    assert len(model['animations'])==1 and model['materials'] and model['meshes'],path
    assert all('uri' not in f for k in ('buffers','images') for f in model.get(k,[])),path
    assert all('COLOR_0' in prim['attributes'] for m in model['meshes'] for prim in m['primitives']),path
    return model

def audit_sources():
    ref=data('references/roster_refs.json')
    cast=ref['racers']
    assert cast==data('src/racers.json') and len(cast)==30
    assert len(data('src/poses.json'))==30
    assert sorted(x['no'] for x in cast)==list(range(1,31))
    native=data('qa/native.json')
    same=data('qa/parity.json')
    assert not same['differences']
    packed=set(native['references'].values())
    assert len(packed)==32
    locks=0
    reports={i['name']:i for i in data('qa/glb.json')['characters']}
    with zipfile.ZipFile(ROOT/'illustrations/Naruto_30.zip') as archive:
        assert archive.testzip() is None
        for index,h in enumerate(cast):
            entry=ref['research'][h['no']-1]
            assert h['id']==index and h['full']==entry['subject'] and entry['urls']
            assert h['palette']==entry['adaptation']['measured_or_matched_srgb']
            name=h['slug']
            sample=entry['study']
            raw=archive.read('png/'+Path(sample['file']).name)
            assert sha(raw)==sample['sha256']
            assert raw==read(f'public/prints/{name}.png')==read(sample['file'])
            assert packed_sha(raw) in packed
            mesh=glb(f'public/models/characters/{name}.glb')
            assert len(mesh['meshes'])==5 and len(mesh['skins'][0]['joints'])==26
            total=len(data(f'references/hairmesh/{name}.json'))
            assert total>0 and total==reports[h['name']]['locks']
            assert len(read(f'references/hairmesh/{name}.hairmesh'))>200
            assert 'Portrait  /  '+h['name'] in native['library']
            locks+=total
    for study,design in zip(ref['environment'],['wall','course'],strict=True):
        image=read(study['file'])
        assert image==read(f'public/concepts/{design}.png') and sha(image)==study['sha256']
        assert packed_sha(image) in packed
    course=glb('public/models/konoha_course.glb')
    assert len(course['meshes'])==data('qa/glb.json')['courseMeshes']
    assert {p.stem for p in (ROOT/'public/models/characters').glob('*.glb')}=={i['slug'] for i in cast}
    pilot=data('pilot/review.json')
    for item in [*pilot['files'].values(),*pilot['dependencies'],pilot['input_plan']]:
        assert sha(read('pilot/'+item['path'].replace('\\','/')))==item['sha256'],item['path']
    assert sha(read('pilot/targets.json'))==pilot['plan_sha256']
    assert not pilot['blockers']
    assert all(v['status']=='pass' for v in pilot['findings'].values())
    blend=sha(read('naruto_tournament_final.blend'))
    assert all(data(f"qa/film/dynamics_{c['name']}.json")['sha256']==blend for c in cast[:4])
    for key,n in [('film',4),('roster',30)]:
        summary=data('qa/'+key+'/summary.json')
        assert (n,n*30,840)==(summary['racers'],summary['intervals'],summary['frames'])
        assert not summary['hair_cloth_frames'] and not summary['near_flat']
        assert summary['min_area_ratio']>=.1 and summary['max_ring_relative_error']<.01
        assert max(summary[k] for k in ('max_tangent_m','max_normal_m','max_sole_penetration_m'))<.0001
    for key in ('hairline','guards'):
        rows=data('qa/roster/'+key+'.json')['actors']
        assert len(rows)==30 and all(not row['hits'] for row in rows.values())
    surfaces=data('qa/roster/clearance.json')
    assert surfaces['peak_m']<.0001 and not any(i['clearance'] for i in surfaces['actors'].values())
    assert not any(i['review'] for i in data('qa/roster/trajectory.json'))
    assert len(reports)==30 and max(i['weightError'] for i in reports.values())<.0001
    assert max(max(i['normal'],i['excursion']) for i in reports.values())<.0001
    steps=data('qa/subframes.json')
    assert max(steps['lockedMm'],steps['normalMm'])<.05
    print('Verified 32 matching source sheets,',locks,'HairMesh groups, 31 GLBs, pilot digests, Blend and motion QA.')
    return blend

def audit_browser():
    for path in ('qa/browser.json','qa/portable.json'):
        browser=data(path)
        assert browser['pass'] and len(browser['heats'])==9 and len(browser['glbs'])==31
        assert not browser['errors'] and not browser['warnings']
        assert [x['length'] for x in browser['video']]==[14,6]
    assert len(data('qa/inspector.json')['sample'])==30
    assert data('qa/race.txt')['heats']==2304
    stats=data('qa/performance.json')
    assert not stats['errors'] and len(stats['stats'])==3
    for label,frames in [('decode',840),('side',360)]:
        film=data('qa/film/'+label+'.json')
        assert not film['errors'] and not film['review'] and film['status']=='pass'
        assert film['video']['decoded_frames']==frames and film['audio'] is None
        assert film['video']['codec']=='h264' and film['expected']['size']==[1920,1080]
        assert int(film['expected']['fps'])==60 and film['video']['avg_frame_rate']=='60/1' and film['images']['preview_frames']==frames
    for entry in data('offline/files.json'):
        if (ROOT/'dist').is_dir():assert read('offline/'+entry)==read('dist/'+entry)
    for p in (ROOT/'public').rglob('*'):
        if p.is_file() and (ROOT/'dist').is_dir():
            assert p.read_bytes()==read('dist'/p.relative_to(ROOT/'public'))
    print('Verified both local player tests, build, format, decoding, performance report and app scenarios.')

def sources(full):
    files={}
    def add(file,name=None):
        rel=Path(file).as_posix()
        p=ROOT/rel
        assert p.is_file() and p.resolve().is_relative_to(ROOT) and not p.is_symlink(),rel
        files[name or rel]=p
    def tree(folder):
        for p in (ROOT/folder).rglob('*'):
            rel=p.relative_to(ROOT)
            if p.is_file() and not (set(rel.parts)&{'__pycache__','node_modules','.work','.git'}) and p.suffix.lower() not in {'.log','.blend1','.bak','.tmp','.pyc'}:
                add(rel)
    for folder in ('public','licenses'):tree(folder)
    for f in data('offline/files.json')+['files.json']:add('offline/'+f)
    for rel in ('tools/offline.mjs','start.cmd'):add(rel)
    if full:
        for folder in ('blender_scripts','references','src','qa','pilot','illustrations'):tree(folder)
        for pattern in ('*.mjs','*.py'):
            for p in (ROOT/'tools').glob(pattern):add(p.relative_to(ROOT))
        for rel in ('README.md','PLAYER.md','.gitignore','naruto_tournament_final.blend','inputs.json',
                    'package.json','package-lock.json','index.html','start.sh','tsconfig.json','vite.config.mjs'):add(rel)
    else:add('PLAYER.md','README.md')
    return files

def package(full):
    files=sources(full)
    base='Konoha_Rush' if full else 'Konoha_Rush_Player'
    dest=ROOT/(base+'.zip')
    staging=ROOT/'.work'/('new-'+base+'.zip')
    staging.parent.mkdir(exist_ok=True)
    records=[]
    with zipfile.ZipFile(staging,'w',allowZip64=True) as z:
        for name,path in sorted(files.items()):
            chunk=path.read_bytes()
            records.append(sha(chunk)+'  '+name)
            item=zipfile.ZipInfo(base+'/'+name)
            item.create_system=3
            item.external_attr=(0o100755 if path.name=='start.sh' else 0o100644)<<16
            item.compress_type=zipfile.ZIP_STORED if path.suffix.lower() in ('.png','.jpg','.mp4','.woff2','.blend','.zip') else zipfile.ZIP_DEFLATED
            z.writestr(item,chunk)
        z.writestr(base+'/SHA256SUMS.txt','\n'.join(records)+'\n')
    with zipfile.ZipFile(staging) as z:
        assert len(z.infolist())==len(files)+1
        for record in records:
            hexdigest,name=record.split('  ',1)
            assert sha(z.read(base+'/'+name))==hexdigest,name
    os.replace(staging,dest)
    print(dest.name,len(files),'assets verified,',dest.stat().st_size,'bytes',flush=True)
    return dest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assets',action='store_true',help='Check the design and motion subpackages only')
    p.add_argument('--pack',action='store_true')
    a=p.parse_args()
    if not __debug__:raise SystemExit('Run without -O')
    audit_sources()
    if not a.assets:audit_browser()
    if a.pack:
        if a.assets:raise ValueError('Run the complete audit before packaging.')
        paths=[package(False),package(True)]
        with (ROOT/'SHA256SUMS.txt').open('w',encoding='utf-8') as f:
            for path in paths:
                with path.open('rb') as src:checksum=hashlib.file_digest(src,'sha256').hexdigest()
                f.write(checksum+'  '+path.name+'\n')
