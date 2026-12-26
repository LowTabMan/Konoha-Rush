"""Flaring buttresses, canopy light and underplanting for the production pass."""
def supports(col):
    g=newgeo()
    rng=random.Random(2221)
    for x0,x1,top,r in ((-26,-19,.18,1.3),(-17,-11,.11,1.),(-7.3,-1.7,-.02,1.26),(8.64,12.11,-.47,.86),(15.2,19.5,-.47,1.39),(24.4,29.,.08,1.29),(34.6,39,.08,1.52)):
        x=(x0+x1)*.5+rng.uniform(-1.6,1.2)
        y=rng.uniform(-.6,.6)
        start=V((x,y,-3.22))
        roots=[(x+2.29,y*.25,-15.23),(x+1.26,y+.85,-10.51),(x-.92,y+.25,-6.46),start,(x+.51,y*.53,-2.14)]
        line(g,roots,[r*2.15,r*1.6,r*1.22,r*.91,r*.35],['3D4242','484336','44352D','563B2E','47352C'],n=14)
        # Interleaved bark seams break up the round profiles.
        for j in range(8):
            a=pi*j/4
            d=V((cos(a),sin(a),0))
            ps=[V(q)+d*v*r for v,q in zip((2.08,1.5,1.19,.87,.32),roots)]
            line(g,ps,[.115,.186,.154,.118,.074],rng.choice(['534132','77543B','53382F','3D3730']),n=6)
        for t in (0,1,.43):
            xx=lerp(x0,x1,t)
            # The palm is supported by a separate raised fork.
            end=V((xx,.01,(-.17 if xx==12.11 else top-.377)))
            ps=[start-X*.15,start.lerp(end,.39)+V((.15,-.15,.42)),start.lerp(end,.68)+V((.05,.12,.19)),start.lerp(end,.89)-Z*.045,end]
            line(g,ps,[.68,.56,.452,.361,.271],['49362C','544031','614532','694D37','58442C'],n=10)
            line(g,[p+V((.012,-.19,.13)) for p in ps],[.31,.28,.224,.16,.08],'785034',n=7)
            if t!=.43:
                q=ps[1]+V((rng.uniform(-1.1,1.13),-.61,.43))
                line(g,[ps[0],ps[1],q],[.285,.21,.036],'5F4933',n=7)
                fern(g,q,.78,rng)
                vine(g,q,rng.uniform(1.13,3.54),rng)
                for k in range(3):gem(g,q+X*k*.055,(.17,.16,.036),['D5883D','8A4D29','A76A36'][k],n=9,h=4)
        for j in range(5):
            p=V((x+rng.uniform(-2,2),rng.uniform(-1.,1.),rng.uniform(-6.51,-3.75)))
            crown(g,p,rng.uniform(.85,1.56),rng,True)
    # Downward root boss for the kick cedar. A brass cord indicates the foot level.
    for z in (.724,.79,1.803):
        pts=[V((4+.873*cos(t*pi/24),1.31+.872*sin(t*pi/24),z+.022*sin(t*pi/12))) for t in range(49)]
        pts=[V((p.x,max(.592,p.y),p.z)) for p in pts]
        line(g,pts,.021 if z<1 else .018,'AE823A',n=6)
    return geo_object(col,'Root fans',g,'Cedar')
def background(col):
    g=newgeo()
    rng=random.Random(1539)
    for i in range(36):
        x=i*2.79-43
        y=rng.uniform(11,17)
        z=rng.uniform(-3.9,8.1)
        if i%2==0:
            cedar(g,x,y,-18,25,rng.uniform(.53,1.51),rng)
        p=V((x,y,z))
        for k in range(3):
            off=V((rng.uniform(-3,3),rng.uniform(-1.5,2.),rng.uniform(-.98,2.1)))
            line(g,[p-26*Z-X*1.6,p-7*Z-X*.92,p-3*Z,p-Z,p+off],[1.16,.85,.6,.42,.13],'493B2C',n=7)
            crown(g,p+off,rng.uniform(.92,2.48),rng,True)
        vine(g,p,3.85,rng)
    for k in range(41):
        x=rng.uniform(-38,49)
        z=rng.uniform(6.7,10.12)
        p=V((x,rng.uniform(4.1,9.54),z))
        crown(g,p,rng.uniform(1.55,3.38),rng,True)
    canopy=geo_object(col,'Hanging gardens',g,'Canopy')
    if 'Sun lanes' in bpy.context.scene.objects:return canopy
    g=newgeo()
    # Brush strokes of light, feathered alpha from a vertex-colour ramp.
    for i in range(61):
        x=rng.uniform(-42,45)
        y=rng.uniform(8.43,18.43)
        z=rng.uniform(-10.56,-3.92)
        width=rng.uniform(.18,1.85)
        strength=rng.uniform(.042,.185)
        for j in range(2):
            p=V((x-j*9,y+j*3,z+j*20))
            for a,k in [(-1.,0),(-.56,.64),(-.08,1),(.64,.42),(1.,0)]:
                idx=point(g,p+X*(width*a*(1.9-j)),fade('FFEF91',strength*k*(.53+j*.69)**.5),None)
        for l in range(4):
            q=idx-9+l
            g['f'].append((q,q+1,q+6,q+5))
    o=geo_object(col,'Sun lanes',g,'Rays')
    shafts=o.data.materials[0]
    nodes=shafts.node_tree.nodes
    links=shafts.node_tree.links
    nodes.clear()
    light=nodes.new('ShaderNodeEmission')
    light.inputs['Strength'].default_value=5.1
    attr=nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Ink'
    trans=nodes.new('ShaderNodeBsdfTransparent')
    mixnode=nodes.new('ShaderNodeAddShader')
    out=nodes.new('ShaderNodeOutputMaterial')
    links.new(attr.outputs[0],light.inputs[0])
    links.new(light.outputs[0],mixnode.inputs[0])
    links.new(trans.outputs[0],mixnode.inputs[1])
    links.new(mixnode.outputs[0],out.inputs[0])
    shafts.surface_render_method='BLENDED'
    o.visible_shadow=False
def add_supports(s,n):
    ob=supports(s.collection.children['02  /  Line 1'])
    for j in range(1,n):
        c=s.collection.children['02  /  Line '+str(j+1)]
        other=newobj(c,'L'+str(j+1)+'_'+ob.name,ob.data)
        other.location=lane_base(j)
    background(s.collection.children['01  /  The High Wood'])

def forest_floor(col):
    g=newgeo()
    rng=random.Random(92127)
    # Continuous darker canopy plugs sightlines into the void below the valley.
    for i in range(14):
        for j in range(5):
            p=V((i*8.46-53,j*7.42-12,-12.52+rng.uniform(-1.75,1.58)))
            crown(g,p,7.77,rng,False)
            for k in range(3):crown(g,p+V((rng.uniform(-4,4),rng.uniform(-3.2,3.2),2.71)),rng.uniform(1.63,3.14),rng,True)
    for x in (-52,57):
        for j in range(9):
            y=(j-4)*5.84
            cedar(g,x+rng.uniform(-3.,3.),y,-18.,25.31,rng.uniform(1.39,3.21),rng)
            crown(g,(x,y,rng.uniform(6,13)),rng.uniform(3.43,5.6),rng,True)
    for i in range(42):
        r=rng.uniform(1.5,2.4)
        o=V((rng.uniform(-42,45),rng.uniform(-9.83,-5.62),rng.uniform(-4.83,-1.23)))
        line(g,[o-X*4.15-Z*5.31,o-X*1.94-Z*.49,o+Z*.09],[.43,.34,.12],'49382A',n=8)
        crown(g,o,r,rng,True)
        vine(g,o+Y*.71,r*1.2,rng)
    geo_object(col,'Valley and rim',g,'Canopy')
