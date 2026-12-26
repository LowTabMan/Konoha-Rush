"""An actor-only outer ink line drawn in the native Eevee composite."""
def contour(scene):
    key='Shinobi'
    view=scene.view_layers[0]
    entry=next((x for x in view.aovs if x.name==key),None)
    if entry is None:
        entry=view.aovs.add()
        entry.name=key
        entry.type='VALUE'
    for label in ('Costume','HairMesh','Face'):
        mat=bpy.data.materials[label]
        nodes=mat.node_tree.nodes
        output=next((n for n in nodes if n.type=='OUTPUT_AOV' and n.aov_name==key),None)
        if not output:output=nodes.new('ShaderNodeOutputAOV')
        output.location=(-1490,795)
        output.aov_name=key
        output.inputs['Value'].default_value=1.
    label='Ink  /  Konoha'
    tree=scene.compositing_node_group
    if tree and tree.name!=label:return
    if not tree:
        tree=bpy.data.node_groups.new(label,'CompositorNodeTree')
        scene.compositing_node_group=tree
        tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    else:tree.nodes.clear()
    def node(name,x,y):
        v=tree.nodes.new(name)
        v.location=(x,y)
        return v
    def connect(a,b):tree.links.new(a,b)
    layers=node('CompositorNodeRLayers',-822,362)
    layers.scene=scene
    layers.layer=view.name
    sample=layers.outputs[key]
    dilate=node('CompositorNodeDilateErode',-535,19)
    dilate.inputs['Size'].default_value=1
    connect(sample,dilate.inputs['Mask'])
    edge=node('ShaderNodeMath',-261,146)
    edge.operation='SUBTRACT'
    connect(dilate.outputs[0],edge.inputs[0])
    connect(sample,edge.inputs[1])
    weight=node('ShaderNodeMath',-43,219)
    weight.operation='MULTIPLY'
    weight.inputs[1].default_value=.796
    connect(edge.outputs[0],weight.inputs[0])
    colour=node('ShaderNodeMix',212,466)
    colour.data_type='RGBA'
    colour.inputs[7].default_value=(.011,.008,.021,1.)
    connect(weight.outputs[0],colour.inputs[0])
    connect(layers.outputs['Image'],colour.inputs[6])
    out=node('NodeGroupOutput',535,420)
    connect(colour.outputs[2],out.inputs[0])
    scene.render.use_compositing=True
    return tree

def cloudbanks(scene):
    tree=scene.world.node_tree
    def node(label,x,y):
        v=tree.nodes.new('ShaderNode'+label)
        v.location=(x,y)
        return v
    def insert(a,b,i):tree.links.new(a,b.inputs[i])
    bg=next(n for n in tree.nodes if n.type=='BACKGROUND')
    if bg.inputs[0].is_linked:return
    sky=node('TexCoord',-1740,480)
    ray=sky.outputs['Generated']
    stretch=node('VectorMath',-1532,470)
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(1,1,1.76)
    insert(ray,stretch,0)
    tex=node('TexNoise',-1320,590)
    tex.inputs['Scale'].default_value=3.748
    tex.inputs['Detail'].default_value=4.
    tex.inputs['Roughness'].default_value=.574
    insert(stretch.outputs[0],tex,'Vector')
    layers=node('ValToRGB',-1030,580)
    insert(tex.outputs[0],layers,0)
    marks=layers.color_ramp.elements
    for i,(t,c) in enumerate([(.356,(.088,.399,.801)),(.522,(.267,.684,1.09)),(.564,(.741,.92,1.134)),(.609,(1.13,1.16,1.14)),(.711,(.727,.856,.963))]):
        point0=marks[i] if i<2 else marks.new(t)
        point0.position=t
        point0.color=(*c,1)
    split=node('SeparateXYZ',-1113,147)
    insert(ray,split,0)
    haze=node('MapRange',-889,136)
    haze.inputs[1].default_value=-.328
    haze.inputs[2].default_value=.058
    haze.inputs[3].default_value=0.
    haze.inputs[4].default_value=.64
    insert(split.outputs['Z'],haze,0)
    tint=node('MixRGB',-544,503)
    insert(haze.outputs[0],tint,0)
    insert(layers.outputs[0],tint,1)
    tint.inputs[2].default_value=(.827,.986,1.01,1.)
    insert(tint.outputs[0],bg,0)

def inking(s):
    for name in ('Cedar','Gates','Moss','Canopy','Ridge','HairMesh','Costume','Face','Leaves','Spore'):
        mat=bpy.data.materials.get(name)
        if mat:matgraph(mat,name in ('Costume','HairMesh','Face'),name=='Spore')
    rays=bpy.data.materials.get('Rays')
    if rays:
        for node in rays.node_tree.nodes:
            if node.type=='EMISSION':node.inputs['Strength'].default_value=6.9
    cloudbanks(s)
    contour(s)
