"""Measure mesh contacts against the geometry of each cedar, plus a separate
clearance survey of cuffs, boots, hems, hair, masks and equipment in the route.
Use the --neutral rebuild, where the 30 unwarped clocks are at the same origin.
"""
import argparse,json,sys,bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
for module in ('geometry','route','tailor','motion','audit','gear','wardrobe','insignia','head'):
    path=ROOT/'blender_scripts'/(module+'.py')
    exec(compile(path.read_text(encoding='utf-8'),str(path),'exec'),globals())

def branch_spine(x):
    t=np.where(x<0,(x+28.)/22.,(x-14.)/22.)
    t=np.clip(t,0.,1.)
    return 1.54*np.sin(t*np.pi*2)*np.sin(t*np.pi)

def solid(ob,n,x=0):
    data=ob.data
    rows=list(data.polygons)
    faces=[list(f.vertices) for i,f in enumerate(rows[:n]) if not x or i%17==0]
    return BVHTree.FromPolygons([v.co.copy() for v in data.vertices],faces)

def anatomy(s,c):
    name=c['name']
    body=s.objects[name+'_Costume']
    cloth=coords(body)
    _,_,sho=mounts(c)
    pt=int(np.argmin(np.linalg.norm(cloth-np.array([-.035,-sho,-.194])*proportions(c)[0],axis=1)))
    markers=[list(body['sole.L']),list(body['sole.R']),[pt]]
    names=[s.objects[name+'_'+k] for k in ('Costume','Uniform','Gear','HairMesh','Face')]
    return names,markers

def inspect(out,stride,first=1,last=840,only=(),bake=False,rebuild=()):
    s=bpy.data.scenes['Canopy Cup']
    bpy.context.window.scene=s
    cast=json.loads((ROOT/'src'/'racers.json').read_text(encoding='utf8'))
    if only:cast=[h for h in cast if h['name'] in only or str(h['no']) in only]
    assert len(cast)>0
    for co in s.collection.children:
        if co.name.startswith('Runner  /  '):co.hide_viewport=True
    for c in cast:
        assert s.objects[c['name']].location.length<.00001
        rig=s.objects[c['name']]
        rig.users_collection[0].hide_viewport=False
        if bake:bake_runner(rig,c,0,first-1,last-first+1,first)
        for part in rebuild:
            old=s.objects[c['name']+'_'+part]
            bpy.data.objects.remove(old,do_unlink=True)
            component(rig,c,part,None)
    refs={pad[0]:solid(s.objects['Bough_'+pad[0]],17*max(7,int(6.2*(pad[2]-pad[1]))),1) for pad in PADS}
    refs['wall']=solid(s.objects['Kick_Cedar'],36*14)
    shell={pad[0]:solid(s.objects['Bough_'+pad[0]],17*max(7,int(6.2*(pad[2]-pad[1])))+2) for pad in PADS}
    deps={c['name']:anatomy(s,c) for c in cast}
    results={name:dict(worst_m=0,probes=0,closest=[],clearance={}) for name in deps}
    for frame in range(first,last+1,stride):
        s.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        time=(frame-1)/60
        u=clock(time)
        loads=[(i,k) for i,k in enumerate(PLANTS) if abs(u-k)<=contact_radius(k) and (k!=19 or time>=13.61)]
        surface={pad[0]:s.objects['Bough_'+pad[0]].evaluated_get(graph).matrix_world.translation.copy() for pad in PADS}
        surface['wall']=V((0,0,0))
        near=[p for p in PADS if p[1]-1.07<=u<=p[2]+1.07]
        wall=abs(u-2.)<1.17
        for name,(objects,markers) in deps.items():
            entry=results[name]
            for obj in objects:
                tag=obj.name.split('_')[-1]
                pos=coords(obj.evaluated_get(graph))
                if tag=='Costume':
                    for index,k in loads:
                        key='wall' if k==2 else pad_for(k)[0]
                        ids=markers[2 if k==6 else index%2]
                        tree=refs[key]
                        for ix in ids:
                            p=V(pos[ix])-surface[key]
                            q,normal,face,distance=tree.find_nearest(p)
                            entry['probes']+=1
                            if distance>entry['worst_m']:
                                entry['worst_m']=float(distance)
                                entry['closest']=[frame,key,int(ix),[float(x) for x in p],[float(x) for x in q]]
                def record(part,depth,flat):
                    key=tag+'/'+part
                    if depth<.0005:return
                    flag=entry['clearance'].setdefault(key,dict(frames=0,worst_m=0))
                    flag['frames']+=1
                    if depth>flag['worst_m']:
                        px,py,pz=pos[flat]
                        bind=obj.data.vertices[int(flat)]
                        g=max(bind.groups,key=lambda a:a.weight)
                        flag.update(worst_m=float(depth),frame=frame,vertex=int(flat),bone=obj.vertex_groups[g.group].name,
                            pos=[round(float(t),4) for t in (px,py,pz)],rest=[round(float(t),4) for t in bind.co])
                def interior(indices,tree,offset,label):
                    depth=0.
                    best=0
                    for ix in indices:
                        item=V(pos[ix])-offset
                        q,normal,face,distance=tree.find_nearest(item)
                        if distance>depth and normal.dot(item-q)<0:
                            depth=distance
                            best=ix
                    if depth>.0005:record(label,depth,best)
                if wall:
                    xs=np.where((pos[:,0]>3.11)&(pos[:,0]<4.89)&(pos[:,1]>.60045))[0]
                    if len(xs):interior(xs,refs['wall'],surface['wall'],'wall')
                for key,a,b,level,w in near:
                    height=surface[key].z
                    ids=np.where((pos[:,2]<height-.00049)&(pos[:,0]>2*a)&(pos[:,0]<2*b))[0]
                    if not len(ids):continue
                    local=pos[ids]
                    holes=np.where((abs(local[:,1]-branch_spine(local[:,0]))<=w*1.24)&(local[:,2]>height-1.11))[0]
                    if len(holes):interior(ids[holes],shell[key],surface[key],key)
        if frame%100==1:print('checked',frame,flush=True)
    total=sum(x['probes'] for x in results.values())
    worst=max(x['worst_m'] for x in results.values())
    print('Nearest actual contact surface',total,worst,flush=True)
    info=dict(first=first,last=last,stride=stride,probes=total,peak_m=worst,
        exclusions='Structural polygons only. Excludes paint, pennants, leaves, rope and bark relief. Clearance uses nearest oriented face of the physical trunk or branch hull, vertex tests with .5 mm tolerance.',
        actors=results)
    dest=ROOT/out
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(info,indent=2),encoding='utf-8')
    assert worst<.0001

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    assert bpy.app.background
    parser=argparse.ArgumentParser()
    parser.add_argument('out')
    parser.add_argument('stride',nargs='?',type=int,default=1)
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int,default=840)
    parser.add_argument('--only',nargs='+',default=[])
    parser.add_argument('--rebuild',nargs='+',default=[])
    parser.add_argument('--bake',action='store_true')
    inspect(**vars(parser.parse_args(args)))
