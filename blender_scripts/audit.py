"""Direct evaluated-vertex checks. Execute inside Blender after reopening a saved production file."""
import numpy as np
from mathutils.bvhtree import BVHTree
def coords(o):
    x=np.empty(len(o.data.vertices)*3,dtype=np.float32)
    o.data.vertices.foreach_get('co',x)
    return x.reshape(-1,3)
def rad(x):
    return float(np.mean(np.linalg.norm(x-x.mean(axis=0),axis=1)))
def audit(s,racers,n,offset,folder,quick=False,neutral=False,stride=1):
    folder.mkdir(exist_ok=True,parents=True)
    stats={}
    trace=dict(source='Blender depsgraph material witnesses '+bpy.data.filepath,fps=60,samples=[])
    rings={}
    for i,h in enumerate(racers[:n]):
        name=h['name']
        g=s.objects[name+'_Costume']
        base=coords(g)
        rest={}
        for prop in g.keys():
            if prop.startswith(('elbow','shoulder','hip','thigh','knee')):
                ids=list(g[prop])
                rest[prop]=(ids,rad(base[ids]))
        sole=[list(g['sole.L']),list(g['sole.R'])]
        _,_,sho=mounts(h)
        # Negative-X surface vertex of the palm is planted when the wrist turns forward.
        goal=np.array([-.035,-sho,-.194])*proportions(h)[0]
        palm=int(np.argmin(np.linalg.norm(base-goal,axis=1)))
        rings[name]=[rest,sole,palm]
        stats[name]={'contacts':{},'worst_ring':(0,'',0),'worst_penetration_m':(0,0,''),'peaks':{},'hair_cloth_crossings':[],'hair_overlayers':[],'negative_control':[]}
    prev={}
    for frame in range(1,s.frame_end+1,stride):
        s.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        sample={'frame':frame,'supports':{},'contacts':{},'rotations':{}}
        for lane,h in enumerate(racers[:n]):
            if neutral:lane=0
            name=h['name']
            info=stats[name]
            rest,sole,palm=rings[name]
            rig=s.objects[name].evaluated_get(graph)
            body=s.objects[name+'_Costume'].evaluated_get(graph)
            vertices=coords(body)
            base=lane_base(lane)
            at=(offset+frame-1)/60
            u=clock(lane_time(at,lane))
            prefix='' if not lane else 'L'+str(lane+1)+'_'
            for label,(ids,ref) in rest.items():
                err=abs(rad(vertices[ids])/ref-1)
                if err>info['worst_ring'][0]:info['worst_ring']=(err,label,frame)
            for b in rig.pose.bones:
                if b.name.startswith('Blink'):continue
                q=b.matrix_basis.to_quaternion()
                key=name+'/'+b.name
                if key in prev:
                    angle=math.degrees(2*math.acos(min(1,abs(q.dot(prev[key])))))
                    if angle>info['peaks'].get(b.name,[0])[0]:info['peaks'][b.name]=(round(angle,3),frame)
                prev[key]=q
                if b.name.startswith(('Arm','Fore','Thigh','Calf','Spine')):sample['rotations'][key]=list(q)
            for index,k in enumerate(PLANTS):
                if abs(u-k)>contact_radius(k) or (k==19 and lane_time(at,lane)<13.61):continue
                pad=pad_for(k)
                part='palm' if k==6 else ('left' if index%2==0 else 'right')
                contact=vertices[palm] if k==6 else vertices[sole[index%2][0]]
                observed=V(contact)+base
                if k==2:
                    origin=base+V((4,.6,1.173))
                    quat=Rx(pi/2).to_quaternion()
                else:
                    ob=s.objects[prefix+'Bough_'+pad[0]].evaluated_get(graph)
                    origin=ob.matrix_world.translation+V((k*2,sideflow(k*2),0))
                    quat=mathutils.Quaternion()
                tag=name+'_'+part+'_'+str(k)
                sample['supports'][tag]={'p':list(origin),'q':list(quat)}
                sample['contacts'][tag]={'support':tag,'p':list(observed)}
                local=quat.inverted()@(observed-origin)
                data=info['contacts'].setdefault(tag,{'start':list(local),'max_drift_m':0,'max_normal_m':0,'samples':0,'first_frame':frame})
                data['samples']+=1
                data['max_drift_m']=max(data['max_drift_m'],(local-V(data['start'])).length)
                data['max_normal_m']=max(data['max_normal_m'],abs(local.z))
                if k==4:info['negative_control'].append(float(origin.z))
            for side,ids in enumerate(sole):
                pts=vertices[ids]
                for pad in PADS:
                    if pad[1]-.65<u<pad[2]+.65:
                        hit=pts[(pts[:,0]>=2*pad[1])&(pts[:,0]<=2*pad[2])&(abs(pts[:,1]-sideflow(2*u))<.42)]
                        if len(hit):
                            sink=float(support(pad,u)-hit[:,2].min())
                            if sink>info['worst_penetration_m'][0]:info['worst_penetration_m']=(sink,frame,pad[0]+' '+str(side))
            if not quick:
                hair=s.objects[name+'_HairMesh'].evaluated_get(graph)
                overlaps=BVHTree.FromObject(body,graph).overlap(BVHTree.FromObject(hair,graph))
                if overlaps:info['hair_cloth_crossings'].append((frame,len(overlaps)))
                for detail in ('Uniform','Gear'):
                    ob=s.objects.get(name+'_'+detail)
                    if ob:
                        pairs=BVHTree.FromObject(ob.evaluated_get(graph),graph).overlap(BVHTree.FromObject(hair,graph))
                        if pairs:
                            info['hair_overlayers'].append((frame,detail,len(pairs),pairs[0][0],pairs[0][1]))
        trace['samples'].append(sample)
    for name,i in stats.items():
        drop=i['negative_control']
        i['negative_control']=max(drop)-min(drop) if drop else None
        print(name,'peak ring deviation and sink',i['worst_ring'],i['worst_penetration_m'],'hair/cloth',len(i['hair_cloth_crossings']),i['hair_cloth_crossings'][:2])
        print('hair/uniform',len(i['hair_overlayers']),i['hair_overlayers'][:2])
        print('fastest',sorted(i['peaks'].items(),key=lambda item:-item[1][0])[:6])
        print('contact errors',[(k,round(v['max_drift_m'],5),round(v['max_normal_m'],5)) for k,v in i['contacts'].items() if max(v['max_drift_m'],v['max_normal_m'])>.0001])
    (folder/'surfaces.json').write_text(json.dumps(stats,indent=2))
    (folder/'trace.json').write_text(json.dumps(trace,separators=(',',':')))
