"""Recheck evaluated Blender geometry and emit local motion and surface reports.
Optional developer tool. The app and .blend playback have no Python dependency.
"""
from pathlib import Path
import argparse,os,json,subprocess,sys,tempfile,shutil
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
FRAMES=[1,36,102,128,165,180,223,285,301,341,378,381,420,438,463,481,509,541,547,552,560,580,615,659,676,718,762,783,792,796,800,803,815,835,840]
JOINTS=['Thigh.L','Calf.L','Sole.L','Thigh.R','Calf.R','Sole.R','Arm.R','Fore.R','Arm.L','Fore.L','Spine','Head']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def output(p,data):Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
    p.add_argument('--skill',type=Path,default=Path.home()/'.codex'/'skills'/'conceptual-smooth-rigging')
    p.add_argument('--blend',type=Path,default=Path('naruto_tournament_final.blend'))
    p.add_argument('--out',type=Path,default=Path('qa/film'))
    p.add_argument('--neutral',action='store_true',help='Use a separate scene of 30 simultaneous neutral export clips.')
    p.add_argument('--checks',nargs='+',default=['trace','motion','skin','dynamics','summary'])
    return p.parse_args()
def summarize(out):
    stats=read(out/'surfaces.json')
    motion=read(out/'motion.json')
    contacts=motion['contacts']
    summary=dict(frames=motion['samples'],racers=len(stats),intervals=len(contacts),samples=sum(i['samples'] for i in contacts),
        max_tangent_m=max(i['excursion_m']['max'] for i in contacts),
        max_normal_m=max(i['normal_abs_m']['max'] for i in contacts),
        max_sole_penetration_m=max(i['worst_penetration_m'][0] for i in stats.values()),
        max_ring_relative_error=max(i['worst_ring'][0] for i in stats.values()),
        hair_cloth_frames=sum(len(set(x[0] for x in d['hair_cloth_crossings']+d['hair_overlayers'])) for d in stats.values()),
        negative_control_m={k:d['negative_control'] for k,d in stats.items()},
        max_bone_step_deg=max(max(x[0] for x in d['peaks'].values()) for d in stats.values()))
    if (out/'skin.json').is_file():
        skin=read(out/'skin.json')
        objs=skin['objects']
        detail=[f for o in objs for f in o['frames']]
        summary.update(skin_meshes=len(objs),skin_frames_per_mesh=len(skin['args']['frames']),
            skin_flags_by_mesh_pct={o['mesh']:round(max(i['flagged']['rest_area_fraction'] for i in o['frames'])*100,4) for o in objs},
            min_area_ratio=min(f['smallest_area']['area_ratio'] for f in detail),
            near_flat=sum(f['near_flat']['count'] for f in detail))
    output(out/'summary.json',summary)
    print({k:v for k,v in summary.items() if not isinstance(v,dict)},flush=True)
    assert len(contacts)==30*len(stats) and summary['max_tangent_m']<1e-4 and summary['max_normal_m']<1e-4
    assert summary['max_sole_penetration_m']<1e-4 and not summary['hair_cloth_frames']
    assert summary['max_ring_relative_error']<.01 and not summary.get('near_flat')
def run(a):
    scripts=a.skill/'scripts'
    out=a.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    roster=read('src/racers.json')[:30 if a.neutral else 4]
    def bg(script,*args):
        return subprocess.run([a.blender,'--background','--offline-mode','--disable-autoexec',a.blend.resolve(),
             '--python-exit-code','1','--python',script,'--',*map(str,args)],check=True)
    if 'trace' in a.checks:
        if a.neutral:bg(ROOT/'blender_scripts/studio.py','library',out,1)
        else:bg(ROOT/'blender_scripts/studio.py','audit',len(roster),0,out)
    if 'motion' in a.checks:
        report=subprocess.run([sys.executable,scripts/'measure_motion.py',out/'trace.json'],capture_output=True,check=True)
        result=json.loads(report.stdout)
        output(out/'motion.json',result)
    if 'skin' in a.checks:
        # Grouping by batches gives the same per-mesh metrics and keeps command lines short.
        parts=['Costume','Uniform','HairMesh']
        result=None
        with tempfile.TemporaryDirectory(dir=out) as d:
            for j in range(0,len(roster),5):
                group=roster[j:j+5]
                meshes=[v for h in group for part in parts for v in ('--mesh',h['name']+'_'+part)]
                dest=Path(d)/('skin'+str(j)+'.json')
                bg(scripts/'scan_skin.py',*meshes,'--frames',*FRAMES,'--groups','bones','--fast','--freeze-diagonal','--json',dest)
                block=read(dest)
                if result is None:result=block
                else:
                    result['args']['mesh']+=block['args']['mesh']
                    result['objects']+=block['objects']
        output(out/'skin.json',result)
    if 'dynamics' in a.checks:
        with tempfile.TemporaryDirectory(dir=out) as d:
            for h in roster:
                name=h['name']
                dest=Path(d)/('dynamics_'+name+'.json')
                bg(scripts/'dynamics.py',dest,'--rig',name,'--start',1,'--end',840,'--isolate','--substeps',2,
                    *[v for k in JOINTS for v in ('--joint',k)])
                shutil.copyfile(dest,out/dest.name)
    if 'summary' in a.checks:summarize(out)
if __name__=='__main__':run(cli())
