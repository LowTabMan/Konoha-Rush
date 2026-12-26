"""Lossless mesh and sampled skeletal export from the active Blender scene."""
def write_glb(s,objects,path,extras=True,resample=False):
    # glTF uses vertex COLOR_0 with a white nonmetallic dielectric.
    # Preserve the Eevee nodes, selection and time in the editing session.
    original={}
    active=bpy.context.view_layer.objects.active
    selected=list(bpy.context.selected_objects)
    frame=s.frame_current
    for ob in selected:ob.select_set(False)
    try:
        for obj in objects:
            obj.select_set(True)
            if obj.type!='MESH':continue
            for slot in obj.material_slots:
                old=slot.material
                if old.name.startswith('GLB_'):continue
                label='GLB_'+old.name
                temp=bpy.data.materials.get(label)
                if not temp:
                    temp=bpy.data.materials.new(label)
                    temp.diffuse_color=(1.,1.,1.,1.)
                    temp.roughness=.83
                    temp.metallic=0.
                    temp.use_backface_culling=False
                    temp.use_nodes=True
                    for n in temp.node_tree.nodes:
                        if n.type=='BSDF_PRINCIPLED':
                            n.inputs['Base Color'].default_value=(1,1,1,1)
                            n.inputs['Roughness'].default_value=.83
                original[obj.name]=old
                slot.material=temp
        bpy.context.view_layer.objects.active=objects[0]
        s.frame_set(1)
        result=bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,
            use_active_scene=True,export_extras=extras,export_vertex_color='NAME',export_vertex_color_name='Ink',
            export_materials='EXPORT',export_yup=True,export_texcoords=False,export_animations=True,
            export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=resample,export_frame_range=True,
            export_frame_step=1,export_def_bones=False,export_anim_slide_to_zero=True,
            export_optimize_animation_size=True,export_skins=True,export_morph=False,
            export_rest_position_armature=True,export_lights=False,export_cameras=False)
        print('GLB',path,result)
    finally:
        for key in original:s.objects[key].material_slots[0].material=original[key]
        for ob in objects:ob.select_set(False)
        for ob in selected:ob.select_set(True)
        bpy.context.view_layer.objects.active=active
        s.frame_set(frame)
def publish_character(s,h,path,resample=True):
    rig=s.objects[h['name']]
    write_glb(s,[rig]+list(rig.children),path,True,resample)
def publish_course(s,path):
    source=s.collection.children['02  /  Line 1']
    trees=s.collection.children['01  /  The High Wood']
    for ob in source.objects:ob['track']=True
    for ob in trees.objects:ob['track']=False
    write_glb(s,list(source.objects)+list(trees.objects),path,True,True)
