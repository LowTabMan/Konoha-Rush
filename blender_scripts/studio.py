"""Offline pilot studies and full assembly, using the same functions as the live build."""
from pathlib import Path
import sys,json,time
ROOT=Path(__file__).resolve().parents[1]
def modules(names):
    for name in names.split():
        p=ROOT/'blender_scripts'/(name+'.py')
        exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'),globals())
modules('geometry route forest insignia head tailor wardrobe gear finish')
args=sys.argv[sys.argv.index('--')+1:]
cmd=args[0]
s=bpy.data.scenes.get('Canopy Cup') or bpy.context.scene
bpy.context.window.scene=s
roster=json.loads((ROOT/'references'/'roster_refs.json').read_text(encoding='utf8'))['racers']
def still(path):
    s.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True,scene=s.name)
def save(path):
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/path),compress=True)
if cmd=='portraits':
    lights=s.collection.children['03  /  Sky and cameras']
    s.eevee.taa_render_samples=8
    for j in range(3):s.objects[roster[j]['name']].data.pose_position='REST'
    cam=shot(lights,'Atelier',58)
    s.camera=cam
    for co in s.collection.children:
        if not (co.name.startswith('Runner') or co==lights):co.hide_render=True
    for j in range(3):
        rig=s.objects[roster[j]['name']]
        rig.location=(0,(j-1)*.86,1)
    s.render.resolution_x=1440
    s.render.resolution_y=1050
    for i,(p,t) in enumerate([((5.85,0,1.46),(0,0,1.06)),((3.26,-3.04,1.73),(0,0,1.57)),((-5.85,0,1.32),(0,0,1.06))]):
        look(cam,p,t)
        still('.work/studio'+str(i)+'.png')
    for j in range(3):
        rig=s.objects[roster[j]['name']]
        rig.location=(0,0,1.)
        for k in range(3):s.collection.children['Runner  /  '+roster[k]['name']].hide_render=j!=k
        for l,p in enumerate([(1.46,-.69,1.78),(0,-1.69,1.73)]):
            look(cam,p,(-.05,0,1.0+.695*rig['rigScale']))
            still('.work/head'+str(j)+str(l)+'.png')

modules('motion cameras')
if cmd=='test':
    s.render.resolution_percentage=int(args[1])
    s.eevee.taa_render_samples=int(args[2])
    for name in ['Tracking','Witness']:
        s.camera=s.objects[name]
        for j in args[3:]:
            s.frame_set(int(j))
            still('.work/'+name+j+'.png')

if cmd=='audit':
    modules('audit')
    audit(s,roster,int(args[1]),int(args[2]),ROOT/args[3],'quick' in args)

if cmd=='reach':
    for u in (5.82,5.87,5.91,6,6.1,6.13,6.165):
        h=roster[0]
        sc,w=proportions(h)
        root,r=pose(h,u,9)
        shoulder=root+sc*(r['Pelvis']@Z*.14+r['Spine']@V((0,-.214*w,.305)))
        hand=shoulder-sc*(.315*r['Arm.R']@Z+.29*r['Fore.R']@Z)
        target=V((12.295,-.281,support(PADS[3],u)+.035*sc))
        print(u,'origin',shoulder,'wrist',hand,'target',target,'need',(target-shoulder).length/sc)
    g=s.objects[h['name']+'_Costume']
    goal=V((-.035,-.214,-.194))*sc
    point=min(g.data.vertices,key=lambda v:(v.co-goal).length)
    print(point.co,[(g.vertex_groups[t.group].name,t.weight) for t in point.groups])

if cmd=='legs':
    for f in range(int(args[1]),int(args[2])):
        t=(240+f-1)/60
        u=clock(t)
        h=roster[0];sc,w=proportions(h)
        root,r=pose(h,u,t)
        k=args[3]
        p=root+r['Pelvis']@Y*((1 if k=='.L' else -1)*.098*sc)
        a=p-(r['Thigh'+k]@Z+r['Calf'+k]@Z)*(.455*sc)
        knee=math.degrees((r['Thigh'+k].transposed()@r['Calf'+k]).to_quaternion().angle)
        print('%3d %5.2f root %.2f ankle %.2f %.2f %.2f knee %.1f'%(f,u,p.z,a.x,a.y,a.z,knee))

if cmd=='tune':
    count=int(args[1])
    if 'refit' in args:
        for i,h in enumerate(roster[:count]):
            rig=s.objects[h['name']]
            ob=s.objects[h['name']+'_Uniform']
            bpy.data.objects.remove(ob,do_unlink=True)
            component(rig,h,'Uniform',wardrobe)
    offset=int(args[2])
    s.frame_end=int(args[3])
    for lane,h in enumerate(roster[:count]):
        rig=s.objects[h['name']]
        bake_runner(rig,h,lane,offset,s.frame_end)
    shoot(s,s.collection.children['03  /  Sky and cameras'],offset,s.frame_end)
    if 'save' in args:save('.work/'+args[4]+'.blend')
    modules('audit')
    audit(s,roster,count,offset,ROOT/'.work'/args[4],'quick' in args)

def angle(name):
    s.camera=s.objects[name]
    lane=int(name[-1])-1 if name.startswith('Contact_') else -1
    s.render.resolution_x=640 if lane>=0 else 1920
    s.render.resolution_y=1080
    if lane>=0:
        for i,h in enumerate(roster):
            member=s.collection.children.get('Runner  /  '+h['name'])
            if member:member.hide_render=i!=lane
            track=s.collection.children.get('02  /  Line '+str(i+1))
            if track:track.hide_render=i!=lane
def render_sequence(camera,folder,samples,first,last):
    angle(camera)
    s.eevee.taa_render_samples=samples
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.compression=8
    s.render.image_settings.color_mode='RGB'
    s.render.use_overwrite=False
    s.render.use_placeholder=False
    dest=ROOT/'.work'/folder/camera
    dest.mkdir(exist_ok=True,parents=True)
    s.render.filepath=str(dest/'####')
    s.frame_start=first
    s.frame_end=last
    s.frame_step=1
    bpy.ops.render.render(animation=True,scene=s.name)
if cmd=='proof':
    s.render.resolution_percentage=int(args[1])
    s.eevee.taa_render_samples=4
    for name in args[2].split(','):
        angle(name)
        for j in args[3:]:
            s.frame_set(int(j))
            still('.work/'+name+'_'+j+'.png')
if cmd=='render':
    for name in args[2].split(','):
        render_sequence(name,args[1],int(args[3]),int(args[4]),int(args[5]))

if cmd=='angles':
    angle('Contact_1')
    s.render.resolution_percentage=46
    s.eevee.taa_render_samples=4
    cam=s.camera
    cam.animation_data_clear()
    for f in (141,):
        s.frame_set(f)
        center=V((4,.19,1.66))
        k=0
        for elev in (.19,.88,1.16):
            for az in (1.42,.82,0,-.82,-1.42):
                eye=center+4.13*V((sin(az)*cos(elev),-cos(az)*cos(elev),sin(elev)))
                look(cam,eye,center)
                still('.work/an'+str(k)+'.png')
                k+=1

if cmd=='coverage':
    modules('audit')
    dest=ROOT/args[2]
    dest.parent.mkdir(parents=True,exist_ok=True)
    stats={}
    for lane in range(int(args[1])):
        for name in (['Tracking','Contact_1'] if lane==0 else ['Contact_'+str(lane+1)]):
            if name not in s.objects:continue
            cam=s.objects[name]
            w0=1920 if name=='Tracking' else 640
            j=roster[lane]
            rig=s.objects[j['name']]
            first,last=(1,s.frame_end) if name=='Tracking' or len(args)<5 else (int(args[3]),int(args[4]))
            data=dict(first=first,last=last,min_margin=[5000.,0,''],max_head=0.,min_head=5000.,off_frames=[])
            for f in range(first,last+1):
                s.frame_set(f)
                graph=bpy.context.evaluated_depsgraph_get()
                view=cam.evaluated_get(graph)
                vp=view.calc_matrix_camera(graph,x=w0,y=1080)@view.matrix_world.inverted()
                for obj in rig.children:
                    g=obj.evaluated_get(graph)
                    mat=np.array(vp@g.matrix_world,dtype=np.float32)
                    vertices=coords(g)
                    clip=vertices@mat[:,:3].T+mat[:,3]
                    xy=clip[:,:2]/clip[:,3:4]
                    margin=float(np.min((1.-np.abs(xy))*np.array([w0,1080]))*.5)
                    if margin<data['min_margin'][0]:data['min_margin']=[margin,f,obj.name]
                    if margin<0:data['off_frames'].append([f,obj.name,round(margin,2)])
                    if obj.name.endswith('_Face'):
                        radius=float(np.ptp(xy[:,1])*540)
                        data['max_head']=max(data['max_head'],radius)
                        data['min_head']=min(data['min_head'],radius)
            stats[name]=data
            print(name,data['min_margin'],round(data['min_head']),round(data['max_head']),len(data['off_frames']))
    dest.write_text(json.dumps(stats,indent=2))

if cmd=='cast':
    lights=s.collection.children['03  /  Sky and cameras']
    cam=shot(lights,'Character lineup',56)
    s.camera=cam
    cam.data.type='ORTHO'
    s.eevee.taa_render_samples=6
    s.render.resolution_percentage=100
    s.render.resolution_x=2000
    s.render.resolution_y=853
    for co in s.collection.children:
        if co!=lights:co.hide_render=True
    for h in roster:
        rig=s.objects[h['name']]
        rig.data.pose_position='REST'
    dest=ROOT/args[1]
    dest.mkdir(exist_ok=True,parents=True)
    byprint=sorted(roster,key=lambda h:h['no'])
    for row in range(6):
        group=byprint[row*5:row*5+5]
        for h in roster:
            co=s.collection.children['Runner  /  '+h['name']]
            co.hide_render=h not in group
            co.hide_viewport=False
        for num in args[2:]:
            shot_no=int(num)
            spacing=[1.168,1.486,1.216,.674][shot_no]
            radius=spacing*5
            cam.data.ortho_scale=radius
            s.render.resolution_y=[853,704,827,505][shot_no]
            aim=[1.04,1.05,1.04,1.61][shot_no]
            look(cam,(6,0,aim),(0,0,aim))
            for j,h in enumerate(group):
                ob=s.objects[h['name']]
                ob.location=(0,(j-2)*spacing,ob['rigScale'] if shot_no<3 else 1.65-.718*ob['rigScale'])
                ob.rotation_euler.z=[-.112,pi/2,pi,-.378][shot_no]
            still(dest/('cast'+str(shot_no)+'_'+str(row)+'.png'))

if cmd in ('refit','refine'):
    for idx,h in enumerate(roster):
        if idx<3:continue
        rig=s.objects[h['name']]
        for k in ('HairMesh','Gear','Uniform','Costume','Face'):
            old=s.objects.get(h['name']+'_'+k)
            if old:bpy.data.objects.remove(old,do_unlink=True)
            if k=='HairMesh':
                locks=json.loads((ROOT/'references'/'hairmesh'/(h['slug']+'.json')).read_text())
                hair_piece(rig,h,locks)
            else:component(rig,h,k,None,'Face' if k=='Face' else 'Costume')
    if cmd=='refine':save('.work/'+args[1]+'.blend')
if cmd in ('library','refit'):
    modules('audit')
    members=roster if len(args)<4 else [roster[int(i)] for i in args[3:]]
    for h in roster:
        col=s.collection.children['Runner  /  '+h['name']]
        col.hide_viewport=h not in members
    audit(s,members,len(members),0,ROOT/args[1],False,True,int(args[2]))

if cmd=='collisions':
    modules('audit')
    for h in roster:
        rig=s.objects[h['name']]
        hair=s.objects[h['name']+'_HairMesh']
        found=set()
        for f in (1,41,131,221,301,378,422,503,538,541,545,551,579,791,831):
            s.frame_set(f)
            graph=bpy.context.evaluated_depsgraph_get()
            tree=BVHTree.FromObject(hair,graph)
            for part in ('Costume','Uniform','Gear'):
                o=s.objects.get(h['name']+'_'+part)
                if not o:continue
                pairs=BVHTree.FromObject(o,graph).overlap(tree)
                if not pairs:continue
                for a,b in pairs:
                    ob=o.data.vertices[o.data.polygons[a].vertices[0]]
                    bind=hair.data.vertices[hair.data.polygons[b].vertices[0]].co/rig['rigScale']-V((0,0,.718))
                    group=o.vertex_groups[ob.groups[0].group].name
                    key=(group,part)
                    if key not in found:
                        print(h['name'],f,part,group,tuple(round(x,2) for x in ob.co/rig['rigScale']),'vs',tuple(round(x,2) for x in bind))
                        found.add(key)

if cmd=='showcase':
    count=int(args[1])
    for h in roster:
        col=s.collection.children['Runner  /  '+h['name']]
        col.hide_render=col.hide_viewport=h['id']>=count
    for lane,h in enumerate(roster[:count]):
        rig=s.objects[h['name']]
        bake_runner(rig,h,lane,0,840)
    s.timeline_markers.clear()
    light=s.collection.children['03  /  Sky and cameras']
    shoot(s,light,0,840)
    review_cameras(s,light,0,840,count)
    s.frame_set(1)
    save('.work/'+args[2]+'.blend')

if cmd=='direct':
    s.timeline_markers.clear()
    light=s.collection.children['03  /  Sky and cameras']
    shoot(s,light,0,840)
    s.render.resolution_percentage=40
    s.eevee.taa_render_samples=4
    for j in args[1:]:
        s.frame_set(int(j))
        still('.work/cine'+j+'.png')
if cmd=='probe_mesh':
    obj=s.objects[args[1]]
    for i in args[2:]:
        v=obj.data.vertices[obj.data.polygons[int(i)].vertices[0]]
        print(int(i),v.co,[obj.vertex_groups[t.group].name for t in v.groups])

if cmd=='deliver':
    modules('delivery')
    # Only the background copy is cleaned. Preserve every other live Blender scene.
    assert bpy.app.background and s.name=='Canopy Cup' and len([o for o in s.objects if o.type=='ARMATURE'])==30
    for other in list(bpy.data.scenes):
        if other!=s:bpy.data.scenes.remove(other)
    for o in s.objects:
        if o.type=='MESH' and 'Ink' in o.data.color_attributes:o.data.color_attributes.active_color_index=0
    for h in roster:
        rig=s.objects[h['name']]
        rig.animation_data.action.name=h['name']+' • 14s'
    view_delivery(s)
    s.camera=s.objects['Tracking']
    s.frame_set(1)
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    save(args[1] if len(args)>1 else 'naruto_tournament_final.blend')
if cmd=='verify':
    modules('delivery')
    rigs=[o for o in s.objects if o.type=='ARMATURE']
    assert len(rigs)==30
    assert len(bpy.data.scenes)==1
    assert not bpy.data.libraries
    refs=[img for img in bpy.data.images if img.name.startswith('Reference  /  ')]
    assert len(refs)==32 and all(img.packed_file and img.packed_file.size>1000 for img in refs)
    assert all(o.get('Portrait Image') and o['Portrait Image'].packed_file for o in rigs)
    assert len([a for a in bpy.data.actions if a.name.startswith('Portrait  /  ') and a.asset_data])==30
    assert s.frame_start==1 and s.frame_end==840 and s.render.fps==60
    assert s.camera.name=='Tracking'
    assert all(r.animation_data and r.animation_data.action and len(r.data.bones)==26 and len(r.children)==5 for r in rigs)
    assert all(bpy.data.actions.get(t[0]) and bpy.data.actions[t[0]].asset_data for t in TAKES)
    assert all(o.data.color_attributes.get('Ink') for o in s.objects if o.type=='MESH')
    report=dict(blender=bpy.app.version_string,scene=s.name,objects=len(s.objects),
        rig_count=len(rigs),packed_references={img.name:img.packed_file.size for img in refs},rigs={o.name:dict(bones=len(o.data.bones),meshes=len(o.children),action=o.animation_data.action.name) for o in rigs},
        assets=[a.name for a in bpy.data.actions if a.asset_data],linked_libraries=len(bpy.data.libraries),
        cameras=[o.name for o in s.objects if o.type=='CAMERA'],fps=s.render.fps,frames=s.frame_end,
        takes=TAKES,markers={m.name:m.frame for m in s.timeline_markers},samples=[])
    for f in (1,107,128,237,301,381,462,541,585,620,698,712,761,786,801,819,840):
        s.frame_set(f)
        graph=bpy.context.evaluated_depsgraph_get()
        ps={h['name']:list(s.objects[h['name']].evaluated_get(graph).pose.bones['Path'].matrix.translation) for h in roster[:4]}
        report['samples'].append(dict(frame=f,positions=ps))
    assert all(report['samples'][-1]['positions'][h['name']][0]>37.8 for h in roster[:4])
    target=ROOT/(args[1] if len(args)>1 else 'qa/reopen.json')
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print('Reopened',len(s.objects),len(rigs),'rigs, actions, references and pose sampling passed')


if cmd in ('atelier','install_portraits','portrait_test'):
    modules('stand audit')
    fresh=cmd=='atelier'
    if fresh:
        for i,h in enumerate(roster[:int(args[1])]):
            rig=s.objects[h['name']]
            for k in ('Costume','Uniform','Face','HairMesh','Gear'):
                old=s.objects.get(h['name']+'_'+k)
                if old:bpy.data.objects.remove(old,do_unlink=True)
                if k=='HairMesh':
                    locks=json.loads((ROOT/'references'/'hairmesh'/(h['slug']+'.json')).read_text())
                    hair_piece(rig,h,locks)
                else:component(rig,h,k,None,'Face' if k=='Face' else 'Costume')
        save('.work/'+args[2]+'.blend')
    else:
        basis=[]
        for h in roster:
            rig=s.objects[h['name']]
            rig.users_collection[0].hide_viewport=False
            basis.append(add_portrait(rig,h,True))
        s.frame_set(1)
        graph=bpy.context.evaluated_depsgraph_get()
        result=[]
        for h in roster:
            key=h['name']
            rig=s.objects[key]
            hair=s.objects[key+'_HairMesh']
            tree=BVHTree.FromObject(hair,graph)
            scale=rig['rigScale']
            body=s.objects[key+'_Costume']
            cs=coords(body.evaluated_get(graph))
            item=dict(name=key,hits={},floor=[float(cs[list(body['sole'+side]),2].min()) for side in ['.L','.R']])
            for part in ('Costume','Uniform','Gear'):
                ob=s.objects[key+'_'+part]
                pairs=BVHTree.FromObject(ob,graph).overlap(tree)
                if pairs:
                    a,b=pairs[0]
                    vertex=ob.data.vertices[ob.data.polygons[a].vertices[0]]
                    base=hair.data.vertices[hair.data.polygons[b].vertices[0]].co/scale-V((0,0,.718))
                    group=ob.vertex_groups[vertex.groups[0].group].name
                    item['hits'][part]=[len(pairs),group,[round(f,3) for f in base]]
            result.append(item)
            if item['hits'] or max(abs(val) for val in item['floor'])>1e-4:print('stance',item)
        print('checked',len(result),'portraits')
        (ROOT/args[1]).write_text(json.dumps(basis,separators=(',',':')))
        (ROOT/args[2]).write_text(json.dumps(result,indent=2))
        if cmd=='install_portraits':save('.work/'+args[3]+'.blend')


if cmd=='lens':
    from mathutils.bvhtree import BVHTree
    import numpy as np
    # Freeze scenery at frame 1. This is a conservative near-lens check. Actors
    # and elastic surfaces are inspected separately at their evaluated times.
    for col in s.collection.children:
        if col.name.startswith('Runner  /'):col.hide_viewport=True
    s.frame_set(1)
    g=bpy.context.evaluated_depsgraph_get()
    trees=[]
    for o in s.objects:
        if o.type!='MESH' or not o.visible_get() or 'Leaves_' in o.name or o.name in ('Sun lanes',) or abs(o.matrix_world.determinant())<.0000001:continue
        origin=o.matrix_world.translation.copy()
        bb=[o.matrix_world@V(v) for v in o.bound_box]
        lo=V(tuple(min(p[i] for p in bb) for i in range(3)))
        hi=V(tuple(max(p[i] for p in bb) for i in range(3)))
        trees.append((o.name,lo,hi,o.matrix_world.inverted(),BVHTree.FromObject(o,g)))
    frames=[]
    counts={}
    for j in range(840):
        pos,aim,roll=camera_state(j/60)
        rotation=(aim-pos).to_track_quat('-Z','Y')@mathutils.Quaternion(Z,roll)
        reach=min(3.1,(aim-pos).length-.96)
        opts=[(name,mat,tree) for name,lo,hi,mat,tree in trees if all(lo[k]-reach<=pos[k]<=hi[k]+reach for k in range(3))]
        problems={}
        for ix in range(-6,7):
            for iy in range(-3,4):
                ray=rotation@V((ix/6*.509,iy/3*.286,-1))
                for name,mat,tree in opts:
                    point0,normal,index,dist=tree.ray_cast(mat@pos,mat.to_3x3()@ray,reach)
                    if dist is None:continue
                    rec=problems.setdefault(name,[0,0,9.,[]])
                    rec[0]+=1
                    if abs(ix)<3 and abs(iy)<2:rec[1]+=1
                    rec[2]=round(min(dist,rec[2]),3)
                    rec[3].append(index)
        if problems:
            frames.append(dict(frame=j+1,problems=problems))
            for name,(n,centre,d,idx) in problems.items():counts.setdefault(name,[]).append((j+1,n,centre,d))
    for name,lst in counts.items():
        print('near lens',name,len(lst),lst[0],lst[-1],max(lst,key=lambda f:f[1]))
    (ROOT/args[1]).write_text(json.dumps(frames,indent=2))
if cmd=='atlas':
    cam=atlas(s,s.collection.children['03  /  Sky and cameras'])
    s.camera=cam
    s.eevee.taa_render_samples=4
    s.render.resolution_percentage=60
    s.frame_set(441)
    for i,coords in enumerate(((4.58,-.52,10.43),(4.746,-3.35,8.33),(-.78,-1.89,8.41),(3.3,.7,7.36),(4,7.8,8.62))):
        look(cam,coords,(5.4,4.14,.21))
        still('.work/atlas'+str(i)+'.png')


if cmd=='lookdev':
    modules('ink village canopy finishline')
    if 'Terrace roots' not in s.objects:
        skyline(s.collection.children['01  /  The High Wood'])
        finishline(s)
        impact(s,4,0,840)
    inking(s)
    if args[1].endswith('.blend'):
        save('.work/'+args[1])
    else:
        s.render.resolution_percentage=int(args[1])
        s.eevee.taa_render_samples=8
        angle(args[2])
        for frame in args[3:]:
            s.frame_set(int(frame))
            still('.work/ink_'+frame+'.png')
