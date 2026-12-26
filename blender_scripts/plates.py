"""Front, side and rear lineup of the 30 native portrait Actions, in printed order."""
from pathlib import Path
import bpy,json,sys
ROOT=Path(__file__).resolve().parents[1]
for mod in 'geometry route forest insignia head tailor wardrobe gear motion stand finish'.split():
    f=ROOT/'blender_scripts'/(mod+'.py')
    exec(compile(f.read_text(encoding='utf8'),str(f),'exec'),globals())

def plate(folder,angles):
    assert bpy.app.background
    s=bpy.data.scenes['Canopy Cup']
    bpy.context.window.scene=s
    cast=json.loads((ROOT/'src'/'racers.json').read_text(encoding='utf8'))
    cast.sort(key=lambda member:member['no'])
    out=ROOT/folder
    out.mkdir(parents=True,exist_ok=True)
    for col in s.collection.children:
        if col.name.startswith('Runner  /  '):
            col.hide_viewport=False
            col.hide_render=True
        else:col.hide_render=col.name!='03  /  Sky and cameras'
    lamps=s.collection.children['03  /  Sky and cameras']
    cam=shot(lamps,'Design boards',44)
    cam.data.type='ORTHO'
    cam.rotation_euler=(0,0,0)
    s.camera=cam
    s.render.fps=60
    s.render.resolution_x=2132
    s.render.resolution_y=1186
    s.render.resolution_percentage=100
    s.eevee.taa_render_samples=6
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.use_overwrite=True
    s.render.film_transparent=False
    bg=next(i for i in s.world.node_tree.nodes if i.type=='BACKGROUND')
    for link in list(bg.inputs[0].links):s.world.node_tree.links.remove(link)
    bg.inputs[0].default_value=(.973,.945,.876,1.)
    for h in cast:
        rig=s.objects[h['name']]
        a=bpy.data.actions.get('Portrait  /  '+h['name'])
        if a:
            rig.animation_data.action=a
            rig.animation_data.action_slot=a.slots[0]
        else:add_portrait(rig,h,True)
    s.frame_set(1)
    for orientation in [item for item in angles if item!='roster']:
        width=1.77
        height=2.434
        s.render.resolution_x=2132
        toward=V((1,.185,.02))
        centre=V((0,0,1.091))
        if orientation=='side':toward=V((.098,-1.,.026))
        if orientation=='back':toward=V((-1,.254,.018))
        if orientation=='face':
            width=1.286
            height=.952
            s.render.resolution_x=3530
            centre.z=1.57
            toward=V((1.,.166,.021))
        if orientation=='side':width=1.873
        look(cam,centre+toward.normalized()*5.45,centre)
        cam.data.ortho_scale=width*5
        rows=1 if orientation=='face' else 2
        s.render.resolution_y=int(s.render.resolution_x*rows*height/(width*5))
        right=Z.cross(toward).normalized()
        for block in range(6//rows):
            for i,h in enumerate(cast):
                coll=s.collection.children['Runner  /  '+h['name']]
                coll.hide_render=i//(5*rows)!=block
                if coll.hide_render:continue
                rig=s.objects[h['name']]
                offset=right*((i%5-2)*width)+Z*(height*(.5-((i%10)//5)) if rows==2 else 0.)
                if orientation=='face':
                    offset.z+=.868*(1.808-h['heightM'])
                rig.location=offset
            s.frame_set(1)
            s.render.filepath=str(out/(orientation+str(block)+'.png'))
            bpy.ops.render.render(write_still=True,scene=s.name)

    if 'roster' in angles:lineup(s,lamps,cam,cast,out)

def lineup(s,lamps,cam,cast,out):
    """Single-shot catalogue. The text and background exist only in this background process."""
    import os
    def new_material(tone):
        mat=bpy.data.materials.new('Proof / '+tone)
        mat.use_nodes=True
        nt=mat.node_tree
        nt.nodes.clear()
        light=nt.nodes.new('ShaderNodeEmission')
        light.inputs[0].default_value=tuple((a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4) for a in colour(tone))+(1.,)
        surface=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(light.outputs[0],surface.inputs['Surface'])
        return mat
    swatches={}
    def swatch(tone):
        if tone not in swatches:swatches[tone]=new_material(tone)
        return swatches[tone]
    def polygon_board(points,tone,depth):
        mesh=bpy.data.meshes.new('Paper')
        mesh.from_pydata([(depth,x,z) for x,z in points],[],[list(range(len(points)))])
        mesh.materials.append(swatch(tone))
        return newobj(lamps,'Printed sheet',mesh)
    def rect(x,z,w,h,tone,d=-2.2):
        return polygon_board([(x,z),(x+w,z),(x+w,z+h),(x,z+h)],tone,d)
    def disc(x,z,w,h,tone,d=-2.1):
        return polygon_board([(x+w*cos(j*pi/36),z+h*sin(j*pi/36)) for j in range(72)],tone,d)
    fonts=[]
    windows=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    for face,alt in [('segoeuib.ttf','DejaVuSans-Bold.ttf'),('seguisb.ttf','DejaVuSans.ttf')]:
        choices=[windows/face,Path('/usr/share/fonts/truetype/dejavu')/alt,Path('/System/Library/Fonts/Supplemental/Arial.ttf')]
        fonts.append(next((bpy.data.fonts.load(str(f)) for f in choices if f.is_file()),None))
    def caption(label,x,z,tone,size,align='CENTER',font=0):
        data=bpy.data.curves.new('Line of type','FONT')
        data.align_x=align
        data.align_y='CENTER'
        data.size=size
        data.body=label
        if fonts[font]:data.font=fonts[font]
        data.materials.append(swatch(tone))
        obj=newobj(lamps,'Printed name',data)
        obj.rotation_euler=(pi*.5,0,pi*.5)
        obj.location=(-1.71,x,z)
        return obj
    w,h=2.017,2.724
    cols,rows=6,5
    width=cols*w+.44
    height=rows*h+1.075
    head=rows*h
    look(cam,(8.,0.,height/2),(0.,0.,height/2))
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.ortho_scale=width
    s.render.resolution_x=2592
    s.render.resolution_y=round(2592*height/width)
    s.eevee.taa_render_samples=16
    s.view_settings.exposure=0.
    ink='192B2A'
    orange='F57535'
    rect(-width/2,-.04,width,height+.12,'FAF6EC',-2.4)
    rect(-width/2,head+.185,width,.922,ink)
    rect(-width/2+.24,head+.393,.061,.477,orange,-2.05)
    caption('KONOHA',-width/2+.442,head+.637,'FFFFFF',.525,'LEFT')
    caption('RUSH',-width/2+2.031,head+.637,orange,.525,'LEFT')
    caption('ШИНОБИ   /   30 УЧАСТНИКОВ',width/2-.257,head+.636,'FEF3DE',.27,'RIGHT',1)
    for i,human in enumerate(cast):
        col=i%cols
        line=i//cols
        x=(col-(cols-1)/2)*w
        z=(rows-line-1)*h+.12
        if col:rect(x-w*.5,z+.126,.005,h-.25,'E1DACE')
        if line:rect(x-w*.5+.115,z+h,w-.23,.007,'E1DACE')
        disc(x,z+1.37,.734,.734,'F3E9D7')
        disc(x,z+.416,.614,.041,'E7DECE')
        disc(x,z+.416,.446,.025,'D5CCBD',-2.04)
        caption(str(human['no']).zfill(2),x-w*.5+.125,z+h-.23,'A95B30',.195,'LEFT')
        text_name=human['ru'] if fonts[0] else human['full']
        if human['no']==26:text_name='Райкаге А' if fonts[0] else 'Fourth Raikage'
        caption(text_name,x,z+.174,ink,.206 if len(text_name)<16 else .178)
        rig=s.objects[human['name']]
        rig.users_collection[0].hide_render=False
        rig.location=(0,x,z+.416)
        rig.rotation_euler.z=-.31 if human['no'] in (12,18,22,23) else .207
    s.frame_set(1)
    s.render.filepath=str(out/'roster.png')
    bpy.ops.render.render(write_still=True,scene=s.name)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    plate(args[0],args[1:] or ['front','side','back','face'])
