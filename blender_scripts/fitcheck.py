"""Inspect evaluated HairMesh locks against garment layers, forehead guards and masks.

Designed for the 30 unwarped export clips. Runs in a background copy. To check a new
styling pass, specify --rebuild HairMesh Face Uniform etc. Output is a JSON report.
"""
import bpy
import sys
import argparse
import json
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
def modules(names):
    for name in names.split():
        src=ROOT/'blender_scripts'/(name+'.py')
        exec(compile(src.read_text(encoding='utf-8'),str(src),'exec'),globals())

def rebuild(obj,h,parts):
    for k in parts:
        old=bpy.context.scene.objects.get(h['name']+'_'+k)
        if old:bpy.data.objects.remove(old,do_unlink=True)
        if k=='HairMesh':
            data=json.loads((ROOT/'references'/'hairmesh'/(h['slug']+'.json')).read_text())
            hair_piece(obj,h,data)
        else:
            component(obj,h,k,None,'Face' if k=='Face' else 'Costume')

def fit(scene,arr,step,only_head,wrap,record):
    data={}
    for h in arr:
        item=h['name']
        g=scene.objects[item+'_Face']
        hair=scene.objects[item+'_HairMesh']
        blocks=[]
        for mask in ('plateFaces','wrapFaces') if wrap else ('plateFaces',):
            if mask in g:
                a,b=g[mask]
                faces=[list(f.vertices) for f in g.data.polygons][a:b]
                blocks.append((mask,faces))
        data[item]={'locks':hair['locks'],'checked':([i[0] for i in blocks]+([] if only_head else ['Costume','Uniform','Gear'])),'hits':{}}
        data[item]['regions']=blocks
    frames=[1] if record else sorted(set(list(range(1,scene.frame_end+1,step))+[181,231,286,381,420,461,539,541,544,568,797,840]))
    for frame in frames:
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        for h in arr:
            name=h['name']
            entry=data[name]
            if not entry['checked']:continue
            hair=scene.objects[name+'_HairMesh']
            hg=hair.evaluated_get(graph)
            tree=BVHTree.FromObject(hg,graph)
            scale=scene.objects[name]['rigScale']
            def report(tag,pairs):
                if not pairs:return
                result=entry['hits'].setdefault(tag,dict(count=0,frames=[],bind_samples=[]))
                result['count']+=len(pairs)
                result['frames'].append(frame)
                if len(result['bind_samples'])<12:
                    for _,b in pairs:
                        v=hair.data.vertices[hair.data.polygons[b].vertices[0]]
                        p=v.co/scale-V((0,0,.718))
                        wave=next((x.weight for x in v.groups if hair.vertex_groups[x.group].name=='Slipstream'),0.)
                        val=[*[round(z,3) for z in p],round(wave,3)]
                        if val not in result['bind_samples']:result['bind_samples'].append(val)
                        if len(result['bind_samples'])>=12:break
            if entry['regions']:
                g=scene.objects[name+'_Face'].evaluated_get(graph)
                pts=[v.co.copy() for v in g.data.vertices]
                for label,polys in entry['regions']:
                    report(label,BVHTree.FromPolygons(pts,polys).overlap(tree))
            if not only_head:
                for kind in ('Costume','Uniform','Gear'):
                    ob=scene.objects[name+'_'+kind].evaluated_get(graph)
                    report(kind,BVHTree.FromObject(ob,graph).overlap(tree))
    for k,entry in data.items():
        del entry['regions']
        print(k,entry['locks'],{t:len(rec['frames']) for t,rec in entry['hits'].items()},flush=True)
    return dict(frames=frames,portraits=record,actors=data)

def main():
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--save')
    p.add_argument('--rebuild',nargs='+',default=[])
    p.add_argument('--only',nargs='+',default=[])
    p.add_argument('--stride',type=int,default=10)
    p.add_argument('--head',action='store_true')
    p.add_argument('--wrap',action='store_true')
    p.add_argument('--pose',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    modules('geometry route forest insignia head tailor wardrobe gear motion stand')
    roster=json.loads((ROOT/'references'/'roster_refs.json').read_text(encoding='utf8'))['racers']
    s=bpy.data.scenes['Canopy Cup']
    bpy.context.window.scene=s
    group=[h for h in roster if not a.only or h['name'] in a.only or str(h['no']) in a.only]
    assert group
    for co in s.collection.children:
        if not co.name.startswith('Runner  /  '):continue
        co.hide_viewport=False
    for h in group:
        rig=s.objects[h['name']]
        if a.rebuild:rebuild(rig,h,a.rebuild)
        if a.pose:add_portrait(rig,h,True)
    if a.save:
        assert Path(a.save).name==a.save
        bpy.context.preferences.filepaths.file_preview_type='NONE'
        bpy.context.preferences.filepaths.save_version=0
        s.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'.work'/a.save),compress=True,copy=True)
    for h in roster:
        if h not in group:s.collection.children['Runner  /  '+h['name']].hide_viewport=True
    result=fit(s,group,a.stride,a.head,a.wrap,a.pose)
    out=ROOT/a.out
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
