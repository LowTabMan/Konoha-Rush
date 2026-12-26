"""Small indexed modelling library, also used as source in the Blender MCP session."""
import bpy, math, mathutils, random
pi=math.pi
def V(p):return mathutils.Vector(p)
def sin(a):return math.sin(a)
def cos(a):return math.cos(a)
X=V((1,0,0))
Y=V((0,1,0))
Z=V((0,0,1))
def Rx(a): return mathutils.Matrix.Rotation(a,3,'X')
def Ry(a): return mathutils.Matrix.Rotation(a,3,'Y')
def Rz(a): return mathutils.Matrix.Rotation(a,3,'Z')
def clamp(x,a=0,b=1):return min(b,max(a,x))
def smooth(x):
    t=clamp(x)
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def colour(c):
    if isinstance(c,str):return tuple(int(c[j:j+2],16)/255 for j in (0,2,4))
    return c
def fade(c,t):return tuple(clamp(k*t) for k in colour(c))
def mix(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(colour(a),colour(b)))
def newgeo():return {'v':[],'f':[],'c':[],'w':[],'markers':{}}
def point(g,p,c,w):
    i=len(g['v'])
    g['v'].append(tuple(p))
    g['c'].extend(colour(c))
    g['c'].append(1.)
    g['w'].append(w)
    return i
def mark(g,tag,idx):
    g['markers'][tag]=list(idx)
def bridge(g,a,b,n):
    for j in range(n):
        k=(j+1)%n
        g['f'].append((a+j,a+k,b+k,b+j))
def caps(g,a,b,n):
    g['f'].extend([tuple(a+j for j in reversed(range(n))),tuple(b+j for j in range(n))])
def signed(x,p):return math.copysign(abs(x)**p,x)
def loft(g,rows,c,w=None,n=18,power=1,rot=None,origin=(0,0,0),cap=True):
    # rows: z, radius X, radius Y, offset X/Y, colour, weights
    start=len(g['v'])
    base=V(origin)
    for i,r in enumerate(rows):
        co=r[5] if len(r)>5 else c
        wt=r[6] if len(r)>6 else w
        for j in range(n):
            t=2*pi*j/n
            p=V((signed(cos(t),power)*r[1]+(r[3] if len(r)>3 else 0),signed(sin(t),power)*r[2]+(r[4] if len(r)>4 else 0),r[0]))
            point(g,base+(rot@p if rot is not None else p),co,wt)
        if i:bridge(g,start+(i-1)*n,start+i*n,n)
    if cap:caps(g,start,start+(len(rows)-1)*n,n)
    return start
def gem(g,o,r,c,w=None,n=12,h=8,rot=None,power=1):
    rows=[]
    for j in range(h+1):
        a=(j/h-.5)*3.11
        rows.append((r[2]*signed(sin(a),power),r[0]*cos(a)**power,r[1]*cos(a)**power))
    return loft(g,rows,c,w,n,power,rot,o)
def line(g,ps,r,c,w=None,n=7,ref=None):
    k=len(g['v'])
    ps=[V(q) for q in ps]
    for i,p in enumerate(ps):
        axis=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
        if ref is None:ref=Y if abs(axis.y)<.9 else X
        a=(ref-axis*ref.dot(axis)).normalized()
        b=axis.cross(a)
        ref=a
        rad=r[i] if isinstance(r,list) else r
        for j in range(n):
            t=2*pi*j/n
            point(g,p+rad*(a*cos(t)+b*sin(t)),c[i] if isinstance(c,list) else c,w[i] if isinstance(w,list) else w)
        if i:bridge(g,k+(i-1)*n,k+i*n,n)
    caps(g,k,k+(len(ps)-1)*n,n)
    return k
def ribbon(g,ps,half,c,w=None):
    start=len(g['v'])
    for i,p in enumerate(ps):
        a=V(half[i] if isinstance(half,list) else half)
        for k in (-1,1):
            point(g,V(p)+a*k,c[i] if isinstance(c,list) else c,w[i] if isinstance(w,list) else w)
        j=start+i*2
        if i:g['f'].append((j-2,j-1,j+1,j))
def polygon(g,ps,c,w=None):
    g['f'].append(tuple(point(g,p,c,w) for p in ps))
def makecol(s,name):
    col=bpy.data.collections.new(name)
    s.collection.children.link(col)
    return col
def newobj(col,name,data):
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    return ob
def paint(name):
    mat=bpy.data.materials.get(name)
    if mat:return mat
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    bs=next(n for n in nd if n.type=='BSDF_PRINCIPLED')
    attr=nd.new('ShaderNodeVertexColor')
    attr.layer_name='Ink'
    attr.location=(-520,100)
    mat.node_tree.links.new(attr.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.84
    return mat
def geo_object(col,label,g,material,rig=None,scale=1):
    data=bpy.data.meshes.new(label)
    data.from_pydata(g['v'] if scale==1 else [(x*scale,y*scale,z*scale) for x,y,z in g['v']],[],g['f'])
    data.update()
    data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    color=data.color_attributes.new(name='Ink',type='BYTE_COLOR',domain='POINT')
    color.data.foreach_set('color_srgb',g['c'])
    data.materials.append(paint(material))
    o=newobj(col,label,data)
    for name,ids in g['markers'].items():o[name]=ids
    if rig:
        o.parent=rig
        md=o.modifiers.new('Deform','ARMATURE')
        md.object=rig
        groups={}
        for i,ws in enumerate(g['w']):
            ws={ws:1} if isinstance(ws,str) else ws
            for key,amount in ws.items():
                if amount<=0:continue
                q=round(amount*200)/200
                groups.setdefault(key,{}).setdefault(q,[]).append(i)
        for key,buckets in groups.items():
            vg=o.vertex_groups.new(name=key)
            for amount,ids in buckets.items():vg.add(ids,amount,'REPLACE')
    return o
def activate(ob):
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
def track_action(ob,name,tracks,first=1):
    # Blender layered actions, bulk-linear key insertion.
    anim=ob.animation_data_create()
    action=bpy.data.actions.new(name)
    slot=action.slots.new(ob.id_type,ob.name)
    tracks_layer=action.layers.new('Take')
    strip=tracks_layer.strips.new(type='KEYFRAME')
    ch=strip.channelbag(slot,ensure=True)
    for path,samples in tracks.items():
        for j in range(len(samples[0])):
            vals=[s[j] for s in samples]
            const=max(vals)-min(vals)<.000001
            if const: vals=[vals[0],vals[-1]]
            stride=len(samples)-1 if const else 1
            fc=ch.fcurves.new(data_path=path,index=j)
            fc.keyframe_points.add(len(vals))
            fc.keyframe_points.foreach_set('co',[v for i,x in enumerate(vals) for v in (i*stride+first,x)])
            for key in fc.keyframe_points:key.interpolation='LINEAR'
            fc.update()
    anim.action=action
    anim.action_slot=slot
    return action
def quat_sample(tracks,path,q):
    a=tracks.setdefault(path,[])
    if a and mathutils.Quaternion(a[-1]).dot(q)<0:q.negate()
    a.append(tuple(q))
