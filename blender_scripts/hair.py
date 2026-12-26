"""Run in Blender 5.3 with HairMesh 1.2 enabled. Original locks, not imported models.
Author rails in local X forward, Z up. HairMesh project space is Y up.
Keep editable .hairmesh sources separate from skinned conversion results.
"""
from pathlib import Path
from mathutils import Vector
import json,sys,math,random
from math import pi,cos,sin
from bl_ext.user_default.hairmesh.core import edit,curves,walls,rows,convert,hairmesh_io
from bl_ext.user_default.hairmesh.core.vec3 import V3
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'references'/'hairmesh'
OUT.mkdir(exist_ok=True,parents=True)
def style(h):
    name=h['slug']
    rng=random.Random(h['id']*1729)
    P=edit.new_project(name+'.hairmesh')
    P.settings.step=.023
    P.settings.mergeTrunks=False
    strands=[]
    def lock(title,p,q,u,v,w,depth,basis,shade,wave=0):
        group=edit.addItem(P,'group',None,{'name':title+' %02d'%(len(strands)+1)})
        cs=[]
        guides=[Vector(k) for k in (p,q,u,v)]
        width=Vector(basis).normalized()
        normal=(guides[-1]-guides[0]).cross(width).normalized()
        width=normal.cross((guides[-1]-guides[0]).normalized())
        for j in range(6):
            rail=edit.makeCurve(P,group.id)
            widths=[.66,1.08,.88,.015] if title in ('Stream','Undercut','Wave','Side sweep','Fan') else [.69,1,.62,.016]
            for a,r in zip(guides,widths):
                pt=a+width*(cos(j*pi/3)*r*w)+normal*(sin(j*pi/3)*r*depth)
                rail.anchors.append(edit.newAnchor(P,V3(pt.x,pt.z,-pt.y)))
            curves.rebuildCurve(P,rail)
            cs.append(rail)
        for j,c in enumerate(cs):
            wall=walls.makeSurface(P,c,cs[(j+1)%6])
            wall.p['bulge']=.09
        P.settings.convChecked.append(group.id)
        strands.append((shade,wave,guides[0],guides[-1]))
    kind=h['hair']['shape']
    n=h['hair']['spikes']
    # Each series uses a closed fan of six smoothed HairMesh rails.
    # Head-relative +X is the face, so negative X is travel wind.
    length=h['hair']['tail']
    no=h['no']
    up=Vector((0,0,1))
    spikes=kind in ('sun','flash','silver','frost','duck','shark','bristle','storm','mane','sand','curl','petals')
    slick=kind in ('lion','slick','cloud','pine')
    sidepart=kind in ('snake','raven','indigo','flower','silk','petal','river','tail','twins')
    def gust(title,a,p,q,u,v,w=.052,d=.033,j=.2,k=1.):
        b=Vector((-sin(a),cos(a),0))
        def xyz(c):
            x,r,z=c
            return Vector((x+r*cos(a),r*sin(a),z))
        lock(title,*map(xyz,(p,q,u,v)),w,d,b,k,j)
    if spikes:
        for i in range(n):
            angle=2*pi*(i+.22)/n
            x=cos(angle)
            front=max(0,x)
            rear=max(0,-x)
            top=.13+rng.uniform(-.061,.06)
            spread=.267+rng.uniform(-.037,.035)
            if kind=='silver':
                spread+=rear*.047
                top+=.041+.067*rear
            if kind in ('bristle','shark','curl','sand','petals'):
                spread-=.047
                top-=.017
            if kind in ('storm','mane','duck'):
                spread+=rear*.119
                top-=.142*rear
            if kind=='shark':top+=.07+.085*rear
            if kind=='flash':top-=.045
            if kind=='sun':
                top+=.064*sin(angle*4.74)+.045*front
                spread-=.018*front+.008
                if i%3==1:spread-=.036;top+=.059
            if kind=='frost':spread+=.018
            swept=.066 if kind in ('silver','shark','duck') else 0
            gust('Radiant',angle,(-.005,.047,.118),(-.003,.128,.145),(-swept*.49,.168,.141+.39*(top-.14)),(-swept,spread-.026*front,top),.067,.046,.26,.88+rng.random()*.32)
        for i in range(9):
            a=2*pi*i/9
            p=Vector((.058*cos(a),.061*sin(a),.127))
            v=Vector((.142*cos(a),.153*sin(a),.255+rng.random()*.076))
            if kind in ('silver','shark'):v.x-=.19;v.z+=.014;v.y+=.065
            if kind in ('sun','flash','frost'):v.z+=.014-.068*abs(sin(a))
            if kind=='sun':v.y+=.047*sin(a);v.z-=.022
            if kind in ('bristle','petals','sand','curl'):v.z-=.067;v.x-=.058
            if kind in ('storm','mane','duck'):v.x-=.14;v.z-=.061
            d=v-p
            lock('Crown',p,p+.36*d+up*.028,p+.71*d+up*.015,v,.058,.044,(-sin(a),cos(a),0),1.+.23*rng.random(),.21)
        for s in (-1,1):
            for j in range(3):
                end=-.19-.069*rng.random()-(.092 if kind=='duck' else 0)
                lock('Nape',(-.045,s*.06,.102-j*.05),(-.137,s*.094,.079-j*.047),(-.167,s*.104,.034-j*.056),(end,s*(.168-j*.041),.026-j*.082),.058,.039,(0,1,.23),.74+j*.093,.38)
            lock('Temple',(.03,s*.096,.123),(.098,s*.134,.08),(.092,s*.153,.008),(.066,s*.153,-.069),.04,.022,(1,0,.2),.9,.12)
        if kind in ('sun','flash','silver','duck','sand','petals','curl','storm','mane'):
            for j in range(5):
                f=(j-2)/2
                fringe=-.036 if kind in ('petals','sand','duck') else .048
                if kind in ('storm','mane'):fringe=-.008
                z=fringe+.068*rng.random()+.03*(not j%2)
                if kind=='sun':z=.074+.04*rng.random()
                lock('Bangs',(.054,.084*f,.155),(.13,.129*f,.15),(.172,.127*f,.11),(.191-.069*abs(f),.134*f-.03,z),.039,.025,(0,1,0),1.01,.12)
    elif kind=='bowl' or kind=='cowl':
        for j in range(n):
            a=2*pi*j/n
            end=-.101+.127*max(0,cos(a))
            gust('Bob',a,(0,.032,.153),(0,.139,.163),(-.007,.171,.089),(-.01,.171,end),.048,.024,.072,.85)
    elif slick:
        for j in range(n):
            f=(j/(n-1)-.5)*2
            hairline=.113 if kind=='pine' else .073
            lock('Combed',(.123-.087*abs(f)**2,.134*f,hairline-.069*abs(f)),(.089,.146*f,.188-.099*f*f),(-.091,.15*f,.203-.128*f*f),(-.192,.114*f,.102-.06*f*f),.034,.028,(0,1,-f*.41),.92+rng.random()*.31,.11)
        for s in (-1,1):
            for j in range(3):
                z=-.077+j*.039
                lock('Mullet',(-.072,.113*s,.078),(-.148,s*.134,.034+j*.024),(-.201,s*.115,z+.036),(-length*(.85-.1*j),s*.081,z-.08 if kind=='lion' else z+.01),.05,.032,(0,1,-.4*s),.93,.36)
    if sidepart:
        for s in (-1,1):
            for j in range(n//2+2):
                f=j/(n//2+1)
                a=s*(.87+f*2.35)
                z=-.045 if kind in ('flower','tail','twins') else -.13
                gust('Part',a,(.026,.028,.147),(.018,.112,.163),(.011,.163,.084),(-.018,.191,z-.036*sin(j*4)),.053,.032,.15,.86+.22*rng.random())
        if kind=='indigo':
            for j in range(7):
                f=(j-3)/3
                lock('Blunt fringe',(.084,.083*f,.118),(.138,.11*f,.126),(.158,.116*f,.065),(.164-.042*f*f,.123*f,.012),.033,.021,(0,1,0),.96,.07)
    if sidepart or kind in ('storm','duck','mane','flash'):
        for s in (-1,1):
            for j in range(2):
                z={'raven':-.18,'snake':-.19,'twins':-.196,'petal':-.19,'mane':-.18,'flash':-.198,'duck':-.18,'flower':-.166}.get(kind,-.121)
                lock('Face frame',(.082,.043*s,.155),(.119,.125*s,.11),(.131-j*.035,.14*s,.01),(.102-j*.054,(.125+j*.054)*s,z+.036*j),.045,.022,(1,.47*s,0),1.07-j*.21,.13)
    if kind in ('storm','flower','tail'):
        side=-1 if kind=='storm' else 1
        for j in range(3):
            lock('Veil',(.045,-.06*side,.17),(.134,.01*side,.138),(.188,(.059+.025*j)*side,.054),(.159-.014*j,(.076+j*.03)*side,-.16+.054*j),.052,.027,(0,1,.28*side),1.-.06*j,.15)
    if kind in ('storm','mane','river','snake','indigo','silk','raven','twins','tail','pine','petal','flower'):
        # The lower row keeps the silhouette unbroken while the outer row breaks into points.
        # Each six-rail lock has its own pitch, taper, wind response and ink value.
        width={'storm':.283,'mane':.304,'river':.233,'indigo':.234,'twins':.197,'petal':.182,
               'snake':.183,'silk':.158,'raven':.064,'tail':.116,'pine':.125,'flower':.069}[kind]
        broad=kind in ('storm','mane','river','snake','indigo','silk')
        count={'storm':34,'mane':38,'river':24,'snake':23,'indigo':25,'silk':19,'raven':9,'twins':14,'tail':14,'pine':8,'petal':16,'flower':7}[kind]
        for j in range(count):
            fan=8 if broad else 6
            f=(j%fan-(fan-1)*.5)*2/(fan-1)
            layer=j//fan
            crown=.031+min(.103,.035*layer)
            z=-.083+.072*layer
            size=length*rng.uniform(.814,1.087)*(1.054-abs(f)*.118)
            if kind in ('pine','tail','flower'):
                crown=.152
                z=.201
            if kind=='pine':z+=.114+.06*cos(j)
            if kind=='flower':size*=.76;f=f*.44-1.42;z=.224+.044*cos(j)
            if kind=='twins':
                f=(1 if j%2 else -1)*(.87+.16*f)
                size*=.993
            if kind in ('storm','mane'):
                size-=layer*.081
                z-=.099
            thick=.075 if kind in ('storm','mane','river') else (.061 if broad else .043)
            deep=.048 if broad else .036
            p=(-.092,f*min(.1,width*.6),crown)
            q=(-.189,f*min(.137,width*.79),.82*crown+.034*layer)
            u=(-max(.245,size*.67),f*width,.5*(z+crown)+.053*sin(j))
            v=(-max(.258,size),f*(width+.04)-.026,z+rng.uniform(-.08,.04))
            if kind=='petal':
                a=(-1 if j%2==0 else 1)
                x=.055-(j//2)*.028
                p=(x*.55,a*.084,.091)
                q=(x,a*.14,.072)
                u=(x-.033,a*.164,-.021)
                v=(x-.061,a*(.211+.018*sin(j*2.39)),-.152+.036*sin(j*3.79))
                thick=.047
            if kind=='tail':
                f2=layer*.038
                p=(-.082,.04*f,.148)
                q=(-.186,.066*f,.369+.045*sin(j*1.7))
                u=(-.392,-.201+.121*f,.314+f2+.06*sin(j))
                v=(-size,-.331+.133*f,-.009+f2+.134*sin(j*2.39))
                thick=.064
            if kind=='twins':
                q=(-.161,.142*f,.023)
                u=(-.328,.229*f,-.052+.051*sin(j))
                v=(-size,.319*f+.046*sin(j*2.41),-.069+.134*sin(j*3.17))
            lock('Stream',p,q,u,v,thick,deep,(0,1,.15),.77+.38*rng.random(),.095 if kind=='petal' else 1.)
        if kind in ('storm','mane'):
            for s in (-1,1):
                for i in range(7):
                    dz=.174-.03*i
                    reach=.21+.066*i+.03*sin(i*2.8)
                    lock('Fan',(-.015,.082*s,dz-.023),(-.143,.159*s,dz),(-reach*.7,s*(.218+i*.014),dz-.02),
                         (-reach,s*(.252+.014*i+.046*sin(i*3.7)),dz-.072-.015*i),.071,.042,(0,1,.44*s),.93+.126*sin(i*2.39),.72)
        if kind in ('storm','tail'):
            s=1 if kind=='tail' else -1
            for i in range(4):
                z=(-.201 if kind=='tail' else -.177)+.035*i
                lock('Veil',(.075,-s*.038,.17),(.204,s*.003,.163),(.221,s*(.113-.018*i),.071),
                     (.18,s*(.129-.021*i),z),.047,.018,(0,1,.53*s),.89+.081*i,.028)
        if kind in ('silk','indigo','twins','snake','raven','river','mane'):
            for s in (-1,1):
                for i in range(3):
                    z={'silk':-.318,'indigo':-.243,'twins':-.309,'snake':-.326,'raven':-.231,'river':-.231,'mane':-.361}[kind]
                    # Two flat locks arc across the cheek in front of the jacket opening.
                    lock('Side sweep',(.025,.081*s,.159),(.137,.164*s,.112),(.17,.151*s,-.056),
                         (.187+i*.003,s*(.134+.015*i),z+.035*i),.033,.014,(1,.56*s,0),.99-.096*i,.052)
    T=rows.buildRowTables(P).T
    meshes=convert.convert_groups(P,T)
    assert len(meshes)==len(strands)
    out=[]
    for mesh,(shade,wave,base,tip) in zip(meshes,strands):
        axis=tip-base
        vs=[]
        for r in mesh.data.pos:
            v=Vector((r.x,-r.z,r.y))
            t=max(0,min(1,(v-base).dot(axis)/axis.length_squared))
            vs.append([round(x*10000) for x in (*v,shade*(.69+.41*t),wave*(t**1.41 if wave>.67 else t*t))])
        out.append([vs,mesh.data.faces])
    hairmesh_io.write_project(str(OUT/(name+'.hairmesh')),P)
    reopened=hairmesh_io.read_project(str(OUT/(name+'.hairmesh')))
    print('HairMesh',name,len(meshes),'locks',sum(len(l[0]) for l in out),'verts')
    (OUT/(name+'.json')).write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
    roster=json.loads((ROOT/'references'/'roster_refs.json').read_text(encoding='utf8'))['racers']
    for h in roster[:int(sys.argv[-1])]:
        if not (OUT/(h['slug']+'.json')).exists() or '--force' in sys.argv: style(h)
