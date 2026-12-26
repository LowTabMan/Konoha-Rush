"""Blender shot assembly, action assets and portable camera configuration."""
TAKES=[
('01 Shinobi sprint',1,96),
('02 Branch leap',105,173),
('03 Wall kick vault',279,455),
('04 Palm pivot',503,579),
('05 Landing recovery',443,504),
('06 Burst overtake',590,786),
('07 Victory',786,840)]
def library(s,rig):
    # These are ordinary editable Action data blocks. Motions start at the origin
    # laterally with only the along-course translation rebased on local frame 1.
    source=rig.animation_data.action
    bag=source.layers[0].strips[0].channelbag(rig.animation_data.action_slot)
    for label,lo,hi in TAKES:
        if bpy.data.actions.get(label):continue
        output=bpy.data.actions.new(label)
        slot=output.slots.new('OBJECT',rig.name)
        strip=output.layers.new('Take').strips.new(type='KEYFRAME')
        track=strip.channelbag(slot,ensure=True)
        for orig in bag.fcurves:
            curve=track.fcurves.new(data_path=orig.data_path,index=orig.array_index)
            base=orig.evaluate(lo) if orig.data_path.endswith('location') and orig.array_index==0 else .0
            samples=[lo,hi] if len(orig.keyframe_points)<=2 else list(range(lo,hi+1))
            curve.keyframe_points.add(len(samples))
            curve.keyframe_points.foreach_set('co',[v for i in samples for v in (i-lo+1,orig.evaluate(i)-base)])
            for key in curve.keyframe_points:key.interpolation='LINEAR'
            curve.update()
        output.use_fake_user=True
        output['source_range']=[lo,hi]
        output['reference_height_m']=1.77
        output.asset_mark()
        output.asset_data.description='Konoha / Naruto. Source frames '+str(lo)+'–'+str(hi)+'. 60 fps. Transfer rotations to the other 26-bone armatures and match Path height.'
        print(label,len(track.fcurves))
def stage(s,roster):
    for i,h in enumerate(roster):
        col=s.collection.children['Runner  /  '+h['name']]
        col.hide_render=i>=4
        col.hide_viewport=i>=4
        rig=s.objects[h['name']]
        rig['role']='Final' if i<4 else 'Roster'
        rig['displayName']=h['ru']
        rig['stats']=[h['pace'],h['burst'],h['control']]
        if i>=4:rig.location=(0,(i-3)*2.3+11.7,0)
    s['title']='Naruto • Konoha Tree Race'
    s['clock']='14 seconds. 840 frames at 60 Hz. Branch and runner keys share a clock.'
    s['roster']='Four finalists enabled. To inspect another competitor, enable its Runner collection and use Frame Selected.'
    s['motion']='The seven action assets are cut from Naruto. Each runner also has its complete proportion-specific action.'
    s['references']='references/roster_refs.json'
    s.render.fps=60
    s.frame_start=1
    s.frame_end=840
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.eevee.taa_render_samples=16
    s.render.filepath='//frames/showcase/####'
    s.camera=s.objects['Tracking']
    s.frame_set(1)
def view_delivery(s):
    for obj in bpy.context.selected_objects:obj.select_set(False)
    bpy.context.view_layer.objects.active=s.objects['Naruto']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=7
                space.clip_end=185.
                space.shading.type='SOLID'
                space.shading.color_type='VERTEX'
                space.shading.light='STUDIO'
                space.shading.show_cavity=True
                space.shading.cavity_type='WORLD'


def pack_designs(s,roster,folder):
    def pack(title,file):
        img=bpy.data.images.get(title)
        if not img:
            img=bpy.data.images.load(folder+'/'+file,check_existing=False)
            img.name=title
            img.pack()
            img.filepath='//public/'+file
            img.use_fake_user=True
        return img
    for h in roster:
        p=pack('Reference  /  '+str(h['no']).zfill(2)+'  '+h['full'],'prints/'+h['slug']+'.png')
        s.objects[h['name']]['Portrait Image']=p
    s['Konoha 01']=pack('Reference  /  Konoha 01  Wall kick','concepts/wall.png')
    s['Konoha 02']=pack('Reference  /  Konoha 02  Course','concepts/course.png')
    s['Reference guide']='Image Editor > Reference. Thirty source sheets and two course paintings are packed.'
    return len([i for i in bpy.data.images if i.name.startswith('Reference  /  ') and i.packed_file])
