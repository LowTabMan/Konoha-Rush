"""Compare live-MCP delivery with a rebuild, without rendering or changing the .blend.

Run this script with -- qa/native.json and again on the reconstructed
file with -- qa/rebuilt.json --compare qa/native.json. All positions, topology,
vertex colours, bind matrices, membership, weights and action channels are read.
"""
from pathlib import Path
import bpy
import sys
import argparse
import hashlib
import json
import numpy as np

def digest(*pieces):
    h = hashlib.sha256()
    for part in pieces:
        if isinstance(part,np.ndarray): part = part.tobytes()
        if isinstance(part,str): part = part.encode('utf-8')
        h.update(len(part).to_bytes(8,byteorder='little'))
        h.update(part)
    return h.hexdigest()

def array(collection,key,n,dtype=np.float32):
    v=np.empty(len(collection)*n,dtype=dtype)
    collection.foreach_get(key,v)
    return v

def sampled(value,scale=1_000_000):
    return np.rint(np.array(value,dtype=np.float64)*scale).astype('<i4')

def describe_mesh(ob):
    data=ob.data
    coords=array(data.vertices,'co',3)
    loops=array(data.loops,'vertex_index',1,np.int32)
    faces=array(data.polygons,'loop_start',1,np.int32)
    ink=array(data.color_attributes['Ink'].data,'color_srgb',4)
    result=dict(vertices=len(data.vertices),polygons=len(data.polygons),
                material=ob.material_slots[0].material.name,
                topology=digest(loops,faces),points=digest(sampled(coords)),
                colors=digest(sampled(ink,255).astype('u1')))
    if ob.vertex_groups:
        groups=[v.name for v in ob.vertex_groups]
        records=[(v.index,x.group,x.weight) for v in data.vertices for x in v.groups]
        weights=np.asarray(records,dtype='f8')
        total=np.bincount(weights[:,0].astype(int),weights[:,2],minlength=len(data.vertices))
        result['min_weight_sum']=round(float(total.min()),7)
        result['max_weight_sum']=round(float(total.max()),7)
        result['groups']=groups
        result['weights']=digest(weights[:,:2].astype('<i4'),sampled(weights[:,2]))
        result['bind_to']=ob.parent.name
    return result

def motion(action):
    if not action: return None
    h=action.layers[0].strips[0].channelbag(action.slots[0])
    rows=[]
    total=0
    for channel in sorted(h.fcurves,key=lambda v:(v.data_path,v.array_index)):
        points=channel.keyframe_points
        pts=array(points,'co',2)
        mode=array(points,'interpolation',1,np.int32)
        rows.append(digest(channel.data_path,str(channel.array_index),sampled(pts),mode))
        total+=len(points)
    return dict(channels=len(rows),keys=total,digest=digest(*rows))

def describe():
    s=bpy.data.scenes['Canopy Cup']
    bpy.context.window.scene=s
    s.frame_set(1)
    actor,geometry,channels,poses,objects={},{},{},{},{}
    for ob in s.objects:
        info=dict(kind=ob.type,collection=ob.users_collection[0].name,frame_one=sampled(ob.matrix_basis,10000).tolist())
        if ob.type=='CAMERA':
            info['lens_mm']=round(ob.data.lens,3)
            if ob.data.animation_data and ob.data.animation_data.action:
                channels[ob.name+'.lens']=motion(ob.data.animation_data.action)
        if ob.type=='ARMATURE':
            bind={b.name:[b.parent.name if b.parent else '',sampled(b.matrix_local).tolist()] for b in ob.data.bones}
            actor[ob.name]=dict(bones=len(bind),rest=digest(json.dumps(bind,sort_keys=True)))
        if ob.type=='MESH': geometry[ob.name]=describe_mesh(ob)
        if ob.animation_data and ob.animation_data.action:
            channels[ob.name]=motion(ob.animation_data.action)
        objects[ob.name]=info
    for a in bpy.data.actions:
        if a.asset_data:poses[a.name]=motion(a)
    refs={i.name:digest(i.packed_file.data) for i in bpy.data.images if i.name.startswith('Reference  /  ')}
    return dict(objects=objects,armatures=actor,geometry=geometry,actions=channels,library=poses,references=refs)

def save(file,content):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(content,sort_keys=True,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    report=describe()
    save(a.out,report)
    counts={k:len(v) for k,v in report.items()}
    print(counts,flush=True)
    if a.compare:
        baseline=json.loads(a.compare.read_text(encoding='utf-8'))
        delta=[]
        for group,items in report.items():
            src=baseline[group]
            for name in sorted(set(src)|set(items)):
                if src.get(name)==items.get(name):continue
                lhs,rhs=src.get(name),items.get(name)
                if isinstance(lhs,dict) and isinstance(rhs,dict):
                    detail=[k for k in sorted(set(lhs)|set(rhs)) if lhs.get(k)!=rhs.get(k)]
                else:detail=['absent or different']
                delta.append([group,name,detail])
        verdict=dict(counts=counts,differences=delta,
            precision='Mesh and bind coordinates, weights and key values rounded to 1e-6. Object matrix at frame 1 to 1e-4. Full polygon loops, sRGB bytes, groups, interpolation and reference bytes. Shader trees and workspace layout outside this comparison.')
        save(a.out.parent/'parity.json',verdict)
        print('Differences',len(delta),delta[:25],flush=True)
        if delta:raise ValueError('Check parity.json')

if __name__=='__main__':main()
