"""Production Eevee lighting, stylised light response and distance haze."""
def matgraph(mat,actor,glow=False):
    tr=mat.node_tree
    nd=tr.nodes
    nd.clear()
    def node(t,x,y):
        a=nd.new('ShaderNode'+t)
        a.location=(x,y)
        return a
    def link(a,b,i):
        if isinstance(a,(int,float,tuple)):b.inputs[i].default_value=a
        else:tr.links.new(a,b.inputs[i])
    def mathnode(op,x,y,v,b):
        n=node('Math',x,y)
        n.operation=op
        link(v,n,0)
        link(b,n,1)
        return n.outputs[0]
    def blend(op,x,y,fac,a,b):
        n=node('MixRGB',x,y)
        n.blend_type=op
        link(fac,n,0);link(a,n,1);link(b,n,2)
        return n.outputs[0]
    def ramp(x,y,src,levels):
        n=node('ValToRGB',x,y)
        link(src,n,0)
        r=n.color_ramp
        r.interpolation='LINEAR'
        for i,(p,c) in enumerate(levels):
            e=r.elements[i] if i<2 else r.elements.new(p)
            e.position=p
            e.color=(*c,1.)
        return n.outputs[0]
    attr=node('VertexColor',-1250,520)
    attr.layer_name='Ink'
    alb=attr.outputs[0]
    geo=node('NewGeometry',-2060,-292)
    scale=node('VectorMath',-1850,-292)
    scale.operation='MULTIPLY'
    link(geo.outputs['Position'],scale,0)
    link((1.,1.,.32) if mat.name=='Cedar' else (.7,1.,1.),scale,1)
    tex=node('TexNoise',-1540,-300)
    tex.inputs['Scale'].default_value=1.46 if actor else .74
    tex.inputs['Detail'].default_value=3.0
    link(scale.outputs[0],tex,'Vector')
    mottled=ramp(-1180,-300,tex.outputs[0],[(.31,(.19,.33,.41)),(.49,(.52,.65,.59)),(.525,(1.24,1.17,.82)),(.65,(1.83,1.58,.89))])
    shade=node('BsdfDiffuse',-1710,160)
    shade.inputs[0].default_value=(1,1,1,1)
    rgb=node('ShaderToRGB',-1490,160)
    link(shade.outputs[0],rgb,0)
    levels=[(.025,(.34,.32,.54)),(.17,(.51,.49,.71)),(.186,(.85,.87,.96)),(.475,(1.01,1,.94)),(.49,(1.25,1.18,1.04)),(.92,(1.55,1.38,1.07))]
    if not actor:levels=[(.01,(.29,.43,.51)),(.22,(.50,.65,.66)),(.42,(.96,1.11,.88)),(.82,(1.54,1.59,1.08))]
    light=ramp(-1200,166,rgb.outputs[0],levels)
    surface=blend('MULTIPLY',-828,400,1.,alb,light)
    surface=blend('MULTIPLY',-591,366,.105 if actor else .87,surface,mottled)
    # Smaller patches of light break up the bark and serrate the surface of the track.
    if not actor and not glow:
        brush=node('TexNoise',-1540,-710)
        brush.inputs['Scale'].default_value=7.6 if mat.name!='Cedar' else 5.86
        brush.inputs['Detail'].default_value=3.0
        brush.inputs['Roughness'].default_value=.59
        link(scale.outputs[0],brush,'Vector')
        paint=ramp(-1130,-740,brush.outputs[0],[(.28,(.46,.5,.61)),(.45,(.83,.77,.71)),(.555,(1.06,1.08,.97)),(.586,(1.33,1.27,1.04)),(.746,(1.53,1.44,1.29))])
        surface=blend('MULTIPLY',-372,702,.68 if mat.name in ('Moss','Cedar','Canopy') else .373,surface,paint)
        if mat.name in ('Cedar','Moss','Canopy'):
            # Whorls and long cracks in the cedar, short strokes of light in the moss.
            strips=node('VectorMath',-1910,-1126)
            strips.operation='MULTIPLY'
            link(geo.outputs['Position'],strips,0)
            dim=(1.97,2.01,.229) if mat.name=='Cedar' else ((.568,2.76,3.54) if mat.name=='Moss' else (1.43,1.19,1.71))
            link(dim,strips,1)
            grain=node('TexNoise',-1540,-1150)
            grain.inputs['Scale'].default_value=5.28 if mat.name!='Canopy' else 4.93
            grain.inputs['Detail'].default_value=2.41
            grain.inputs['Roughness'].default_value=.521
            grain.inputs['Distortion'].default_value=.171 if mat.name=='Cedar' else .241
            link(strips.outputs[0],grain,'Vector')
            if mat.name=='Canopy':
                bands=[(.347,(.31,.45,.65)),(.451,(.67,.76,.81)),(.496,(1.13,1.061,.96)),(.564,(1.22,1.19,.96)),(.6,(2.25,1.98,1.276)),(.714,(2.82,2.44,1.478))]
            else:
                bands=[(.293,(.214,.22,.271)),(.412,(.4,.437,.582)),(.445,(.783,.723,.699)),(.528,(1.092,1.076,.956)),(.587,(1.26,1.24,1.07)),(.621,(1.83,1.59,1.32)),(.696,(2.364,2.02,1.44))]
            fibrous=ramp(-1130,-1172,grain.outputs[0],bands)
            surface=blend('MULTIPLY',-68,813,.917 if mat.name=='Cedar' else (.814 if mat.name=='Canopy' else .574),surface,fibrous)
        if mat.name=='Cedar':
            lines=node('VectorMath',-2000,-1555)
            lines.operation='MULTIPLY'
            link(geo.outputs['Position'],lines,0)
            link((21.1,19.7,2.1),lines,1)
            fleck=node('TexNoise',-1540,-1555)
            fleck.inputs['Scale'].default_value=1.665
            fleck.inputs['Roughness'].default_value=.514
            fleck.inputs['Detail'].default_value=2.46
            fleck.inputs['Distortion'].default_value=.506
            link(lines.outputs[0],fleck,'Vector')
            glaze=ramp(-1130,-1555,fleck.outputs[0],[(.335,(.22,.247,.41)),(.414,(.325,.331,.462)),(.447,(.943,.911,.799)),(.576,(1.089,1.083,.939)),(.59,(1.52,1.438,1.31)),(.697,(2.3,1.89,1.58))])
            surface=blend('MULTIPLY',192,813,.723,surface,glaze)
        if mat.name=='Ridge':
            # Beyond the forest the cliff and red roofs catch open sunlight.
            clear=blend('MULTIPLY',-183,1104,.79,alb,(1.251,1.059,.941,1.))
            surface=blend('MIX',165,1088,.478,surface,clear)
    weight=node('LayerWeight',-636,-220)
    weight.inputs[0].default_value=.29
    rim=ramp(-367,-223,weight.outputs['Facing'],[(.54,(0,0,0)),(.72,(.016,.009,.006)),(.86,(.56,.33,.135)),(.98,(.88,.59,.22))])
    luminous=blend('ADD',-30,308,.367 if actor else .085,surface,rim)
    if glow:luminous=blend('MULTIPLY',-25,570,1.,alb,(2.5,2.4,1.56,1.))
    eye=node('CameraData',-45,-275)
    dist=eye.outputs['View Distance']
    fog=ramp(166,-275,mathnode('MULTIPLY',-255,-475,dist,.02),[(.10,(0,0,0)),(.2,(.019,)*3),(.33,(.156,)*3),(.54,(.409,)*3),(.89,(.81,)*3)])
    if actor:fog=mathnode('MULTIPLY',436,-241,fog,.063)
    elif mat.name=='Ridge':fog=mathnode('MULTIPLY',426,-258,fog,.653)
    elif mat.name in ('Moss','Cedar','Gates','Canopy'):
        fog=mathnode('MULTIPLY',411,-279,fog,.76 if mat.name=='Gates' else .911)
    hue=blend('MIX',460,-12,mathnode('MULTIPLY',167,-521,dist,.023),(.021,.123,.14,1.),(.229,.609,.743,1.))
    haze=blend('MIX',734,333,fog,luminous,hue)
    out=node('OutputMaterial',1215,332)
    emitter=node('Emission',975,342)
    link(haze,emitter,0)
    link(emitter.outputs[0],out,0)
def environment(s,samples=6):
    s.render.engine='BLENDER_EEVEE'
    s.eevee.taa_render_samples=samples
    s.eevee.taa_samples=8
    s.render.fps=60
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=15
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=-.08
    s.world=bpy.data.worlds.new('High forest sky')
    s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.63,.888,1.,1.)
    world=s.world.node_tree
    factor=world.nodes.new('ShaderNodeLightPath')
    values=world.nodes.new('ShaderNodeMath')
    values.operation='ADD'
    values.inputs[1].default_value=.045
    world.links.new(factor.outputs['Is Camera Ray'],values.inputs[0])
    world.links.new(values.outputs[0],bg.inputs[1])
    lamps=makecol(s,'03  /  Sky and cameras')
    for label,vec,energy,c in [('East light',(-.35,.49,1.),3.4,(1.,.859,.578)),('Bounce',(1.0,-.52,.31),1.15,(.64,.82,1.))]:
        lamp=bpy.data.lights.new(label,type='SUN')
        lamp.energy=energy
        lamp.angle=.095
        lamp.color=c
        ob=newobj(lamps,label,lamp)
        ob.rotation_euler=V(vec).to_track_quat('Z','Y').to_euler()
        ob.location=V(vec)*12.
        lamp.use_shadow=label=='East light'
    for m in ['Face','Costume','HairMesh','Moss','Cedar','Canopy','Gates','Spore','Leaves']:
        if m in bpy.data.materials:matgraph(bpy.data.materials[m],m in ('Face','Costume','HairMesh'),m=='Spore')
    return lamps
def shot(col,name,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_end=160
    data.clip_start=.034
    ob=newobj(col,name,data)
    ob.rotation_mode='QUATERNION'
    return ob
def look(ob,pos,target,roll=0):
    ob.location=V(pos)
    ob.rotation_quaternion=(V(target)-V(pos)).to_track_quat('-Z','Y')@mathutils.Quaternion(Z,roll)
