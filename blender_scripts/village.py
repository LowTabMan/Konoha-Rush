"""Layered terraces, ceremonial finish arch and warm red roofs in the treetops."""
def seal(g,p,u,v,c,r):
    n=u.cross(v).normalized()
    disc(g,p,u*r,v*r,'211C23')
    disc(g,p+n*.022,u*r*.927,v*r*.927,c)
    arc(g,p+n*.031,u*r*.818,v*r*.818,'402529',.029)
    sign(g,p+n*.055,u*.52*r,v*.52*r,'leaf','34212A',width=.112)
def gate(g,p,w,h):
    red='C63824'
    ink='2D252D'
    for s in (-1,1):
        a=p+Y*w*s
        line(g,[a-Z*.54,a+Z*.38,a+Z*(h-.25)-Y*.14*s,a+Z*h-Y*.15*s],[.211,.205,.152,.176],['6B2921',red,red,ink],n=12)
        for z,r,c in ((.05,.24,ink),(.37,.226,'E3B370'),(h-.55,.194,'E8AD55'),(h-.25,.208,ink)):
            b=a+Z*z-Y*min(.14,z*.034)*s
            line(g,[b,b+Z*.1],r,c,n=10)
        pole=a+Z*(h-.71)
        line(g,[pole-Y*.33*s,pole+Y*1.38*s],.052,'62302B',n=9)
        flag=pole+Y*.77*s-Z*.019
        ps=[flag-Z*j*.226+V((sin(j*.95)*.094,s*.116*sin(.6*j),0)) for j in range(8)]
        ribbon(g,ps,(0,.416,0),['B82B1A','CE301E','D53F21','F0441C','D1391E','AF211D','B02C1F','D73B20'])
        for sig in (-1,1):
            sign(g,ps[3]+X*.131*sig,Y*.241,Z*.24,'leaf','FFE5A1')
    line(g,[p-Y*(w+.62)+Z*(h-.49),p+Y*(w+.62)+Z*(h-.49)],.122,red,n=8)
    bends=[p+Y*(w+.92)*t+Z*(h+.298*abs(t)**4) for t in (-1,-.82,-.63,-.43,0,.43,.63,.82,1)]
    line(g,bends,.197,red,n=8)
    line(g,[v+Z*.194 for v in bends],.156,ink,n=7)
    line(g,[v+Z*.092 for v in bends],.088,'ED6941',n=7)
    for k in (-1,1):seal(g,p+V((k*.238,0,h-.196)),Y*k,Z,'FCE1A0',.79)
def terraces(col):
    g=newgeo()
    rng=random.Random(277)
    # Continuous arch spans up to six racing lines.
    gate(g,V((36.,6.95,0)),8.02,8.421)
    for x,level in ((-31.11,.03),(40.65,-.26)):
        for j in range(6):
            p=V((x,j*2.78,j*1.02+level))
            for k in range(9):
                q=p+X*(k-4)*.31
                lo,hi=q-Y*1.384,q+Y*1.384
                line(g,[lo,hi],.198,rng.choice(['98643E','B88650','A67047','CB9556']),n=8)
                for side in (-1,1):
                    gem(g,q+Y*side*1.251+Z*.195,(.021,.021,.011),'453334',n=6,h=3)
            for k in (-1,1):
                q=p+Y*(1.128*k)
                line(g,[q-X*1.55-Z*.257,q+X*1.55-Z*.257],.129,'61382A',n=8)
                line(g,[q-X*.96-Z*.384,q-X*.11-Z*2.31,q+X*1.14-Z*.379],[.146,.212,.133],'553225',n=7)
            line(g,[p-Z*.231,p-Z*4.76,p+X*.96-Z*11.56],[.457,.682,.792],'4F352E',n=9)
            if x<0 and j%2==0:
                pole=p+Y*1.28+X*.699
                line(g,[pole-Z*.24,pole+Z*3.615],.082,'8B5532',n=8)
                banner=pole+Z*2.554
                line(g,[banner+Y*.14,banner-Y*1.32],.046,'56352B',n=8)
                ribbon(g,[banner-Y*.68-Z*.301*k+X*.083*cos(k) for k in range(6)],(0,.564,0),'C83222')
                sign(g,banner-Y*.68+X*.111-Z*.743,Y*.337,Z*.337,'leaf','FFE59E')
                ribbon(g,[pole+Z*3.281-X*j*.293+Z*.162*sin(j*.91) for j in range(11)],(0,0,.118),'DF3726')
    # Balcony supporters. Low-detail layered silhouettes of varied height, waiting poses, hair and colours.
    for sign0 in (-1,1):
        y=-5.97 if sign0<0 else 17.746
        for row in range(3):
            z=(.18 if sign0<0 else 3.91)+row*.72
            base=V((35.86,y+1.167*sign0*row,z))
            line(g,[base-X*5.61,base+X*5.61],.692,'A77546',n=8)
            for k in range(21):
                p=base+X*(k-10)*.524+Z*.57
                if k%4==0:
                    line(g,[p-Y*sign0*.585-Z*.68,p-Y*sign0*.585+Z*1.08],.064,'62412B',n=7)
                    line(g,[p+Y*.25*sign0-Z*.66,p+X*.51-Z*9.18],[.157,.391],'553928',n=6)
                height=rng.uniform(.71,1.)
                colour0=rng.choice(['171C2C','24283B','4F5541','7C352D','36333B','334354','2F282B','514448'])
                line(g,[p,p+Z*height*.636,p+Z*height*1.19,p+Z*height*1.364],[.126,.149,.206,.11],colour0,n=7)
                gem(g,p+Z*height*1.491,(.144,.139,.161),rng.choice(['B5845B','714734','C39B77']),n=7,h=5)
                gem(g,p+Z*height*1.579+Y*sign0*.051,(.169,.151,.149),rng.choice(['232029','161923','533632']),n=8,h=5)
                for side in (-1,1):
                    shoulder=p+Z*height*1.224+X*side*.149
                    reach=rng.uniform(-.478,.506)
                    line(g,[shoulder,shoulder+X*.114*side-Y*.086*sign0+Z*.44*reach,shoulder+X*.178*side-Y*.216*sign0+Z*reach],[.079,.062,.047],colour0,n=5)
            for dz in (.211,.619,1.04):
                p=base-Y*sign0*.585+Z*(.56+dz)
                line(g,[p-X*5.48,p+X*5.48],.059,'CE995D',n=7)
    geo_object(col,'Gate • Konoha',g,'Gates')
def stone_mask(g,origin,k,rng):
    # Faceted relief chiselled out of a warm sandstone escarpment.
    # Locations below use metres in the cliff frame, with -Y out of the relief.
    origin=V(origin)
    face=['F8B771','EEAF6D','E09A53','F5BB79'][k]
    light=['FFD68E','FFD491','F9BC77','FFDB95'][k]
    mid=['BB7044','C48050','AC653E','C88853'][k]
    crease='764831'
    hair=['B2754A','F6BD78','C48044','FDCC76'][k]
    ratio=[1.,1.078,.963,.941][k]
    def p(x,y,z):return origin+V((x*ratio,y,z))
    def stroke(points,r,c,n=5):
        line(g,[p(x,y,z) for x,y,z in points],r,c,n=n)
    def plane(rows,c):polygon(g,[p(x,y,z) for x,y,z in rows],c)
    # Close-set cross sections, broad zygoma, a separate jaw and neck.
    rings=[(-3.13,1.94,.991,.39),(-2.44,1.43,1.06,.163),(-1.91,.73,.697,.013),(-1.34,.86,1.17,.071)]
    loft(g,[(z,x*ratio,b,0,y,mid) for z,x,b,y in rings],mid,n=9,power=.67,origin=origin)
    rings=[(-1.976,.343,.412,-.912,mid),(-1.806,.637,.681,-.832,face),(-1.49,.887,.932,-.483,face),
        (-1.114,1.12,1.167,-.237,face),(-.594,1.238,1.252,-.112,mid),(-.339,1.299,1.399,-.037,face),
        (.065,1.335,1.281,-.053,face),(.32,1.343,1.319,-.038,mid),(.511,1.326,1.521,-.009,light),
        (1.239,1.328,1.344,.021,face),(1.688,1.122,1.24,.088,light),(1.973,.698,.82,.018,hair)]
    loft(g,[(z,x*ratio,r,0,y,tone) for z,x,r,y,tone in rings],face,n=17,power=.751,origin=origin)
    # Broad nose bridge, shadow beneath nose and stern mouth cut.
    nose=[(-.615,.196,.172,-1.481,mid),(-.458,.319,.286,-1.53,face),(-.35,.233,.31,-1.609,light),
          (.086,.154,.212,-1.416,face),(.5,.244,.124,-1.406,face)]
    loft(g,[(z,w,d,0,y,c) for z,w,d,y,c in nose],face,n=7,power=.68,origin=origin)
    lip=[(-.552,-1.276,-1.04),(-.227,-1.409,-.968),(0,-1.478,-1.02),(.22,-1.411,-.962),(.551,-1.283,-1.04)]
    stroke(lip,[.006,.052,.045,.052,.006],crease)
    stroke([(-.338,-1.432,-1.171),(.019,-1.508,-1.158),(.339,-1.439,-1.163)],[.016,.087,.013],light)
    for s in (-1,1):
        a=.03*cos(7.23*k+s)
        temple=[(.222*s,-1.453,.213+a),(.479*s,-1.465,.447+a),(.944*s,-1.193,.548),(.987*s,-1.143,.182),(.536*s,-1.383,.038)]
        plane(temple,mid)
        stroke([(.19*s,-1.513,.384),(.697*s,-1.496,.578),(.978*s,-1.341,.562),(1.163*s,-1.117,.519)],[.088,.169,.108,.028],light)
        stroke([(.287*s,-1.49,.222+a),(.617*s,-1.503,.265+a),(.979*s,-1.285,.317)],[.021,.067,.017],crease)
        stroke([(.321*s,-1.45,.159),(.659*s,-1.491,.145),(.94*s,-1.298,.229)],[.019,.051,.003],light)
        plane([(.331*s,-1.392,-.048),(.983*s,-1.288,.081),(1.178*s,-1.019,-.339),(.713*s,-1.359,-.338)],light)
        plane([(.169*s,-1.801,-.414),(.405*s,-1.452,-.488),(.171*s,-1.551,-.659)],mid)
        stroke([(.343*s,-1.442,-.618),(.581*s,-1.397,-.834),(.641*s,-1.334,-1.164)],[.006,.041 if k==2 else .017,.004],mid)
        gem(g,p(1.283*s,-.445,-.144),(.244,.242,.468),mid,n=7,h=5,power=.68)
        if k==0:
            stroke([(1.09*s,-.777,1.279),(1.284*s,-.749,.436),(1.454*s,-.479,-.421),(1.495*s,-.327,-1.64),(1.836*s,-.012,-2.523)],[.433,.448,.456,.343,.056],hair,7)
        if k==1:
            stroke([(1.033*s,-1.163,.973),(1.158*s,-1.116,-.198),(.882*s,-1.213,-1.226),(.124*s,-1.489,-1.933)],[.253,.134,.141,.064],light)
            stroke([(.68*s,-1.352,-.229),(.64*s,-1.326,-.823)],[.076,.007],crease)
        if k==2:
            stroke([(.012*s,-1.467,-.709),(.21*s,-1.442,-.78),(.539*s,-1.301,-1.186)],[.093,.138,.005],mid)
            stroke([(.27*s,-1.411,-1.424),(.137*s,-1.436,-1.801),(.045*s,-1.321,-2.18)],[.141,.163,.009],mid)
        if k==3:
            stroke([(1.226*s,-.929,1.028),(1.141*s,-.983,.307),(1.201*s,-1.004,-.797)],[.29,.168,.026],hair)
    # A stone forehead guard with a spiral relief.
    if k!=2:
        for j in range(10):
            x=-1.24+.248*j
            def front(d,z):return (d,-1.509+.484*d*d/1.53,z-.084*d*d)
            plane([front(x,.779),front(x+.25,.779),front(x+.25,1.367),front(x,1.367)],'F1B878' if k!=1 else 'D99354')
        sign(g,p(0,-1.571,1.058),X*.189,Z*.189,'leaf',mid,width=.149)
    else:
        stroke([(-1.25,-.68,1.015),(0,-1.436,1.334),(1.25,-.694,1.036)],[.2,.26,.18],mid,8)
    for j in range(13):
        t=pi*(j-.78)/10.98
        d=V((cos(t),0,sin(t)))
        length=(2.369 if k in (1,3) else 1.928)+rng.uniform(-.094,.396)
        if k==2:length*=.933
        root=p(0,.01,.464)
        lean=.68 if k==3 else .3
        crown=[root+d*.811-Y*.653,root+d*1.467-Y*.41,root+d*length-X*lean+Z*.22+Y*.24]
        line(g,crown,[.572,.493,.033 if k in (1,3) else .273],fade(hair,.917+.11*rng.random()),n=6)
    if k in (0,3):
        for j in range(6):
            sign0=-1 if j<3 else 1
            r=(j%3)*.361+.169
            stroke([(sign0*.117,-.831,2.156),(sign0*r,-1.115,1.888),(sign0*(r+.117),-1.383,1.216-.059*(j%3))],[.376,.288,.052],hair)

def skyline(col):
    g=newgeo()
    rng=random.Random(8801)
    # The upper promenade rests on buttresses down to the valley. Eaves have
    # a stepped lip and a line of cantilevered timber window frames.
    for i in range(24):
        row=i%3
        p=V((18.63+(i//3)*5.981+1.406*row+rng.uniform(-1.3,1.3),18.441+row*2.15+rng.uniform(-.26,.24),-1.719+row*2.157+rng.uniform(-1.06,1.05)))
        tiers=1+(i//3+row)%3
        r=rng.uniform(1.717,2.447)
        if i==13:tiers=4;r=3.094
        stone=rng.choice(['DCAD74','E0C89E','F9D896','F7C997','DDA47E'])
        red=rng.choice(['AA3724','CB502C','7F6261','CD4939','DD5B2C'])
        loft(g,[(-15,1.143*r,1.114*r,0,0,'7C654B'),(-2.76,.947*r,.935*r,0,0,'A88666'),(-.624,.851*r,.841*r)],stone,n=14,origin=p)
        for tier in range(tiers):
            o=p+Z*1.562*tier
            loft(g,[(-.74,.824*r,.824*r),(.456,.858*r,.858*r),(.57,.907*r,.907*r)],stone,n=14,origin=o)
            loft(g,[(.461,r*.884,r*.884,0,0,'84443B'),(.502,r*1.1,r*1.1,0,0,'F9D79A'),
                    (.612,r*1.14,r*1.14,0,0,'E47441'),(.752,r*1.143,r*1.143,0,0,red),
                    (1.182,r*.744,r*.744,0,0,fade(red,.836)),(1.239,r*.691,r*.691)],red,n=16,origin=o)
            for j in range(7):
                t=-pi+j*pi/7+.233
                main=V((cos(t),sin(t),0))
                cross=Z.cross(main)
                q=o+main*(.881*r)
                for k in (-1,1):
                    h=q+cross*(k*.102*r)
                    polygon(g,[h+cross*u*r+Z*z for u,z in ((-.069,-.322),(.069,-.322),(.069,.311),(-.069,.311))],rng.choice(['37333B','523D43','314B53']))
                s0=q+Z*.315
                line(g,[s0-cross*r*.204,s0+cross*r*.204],.042,'A16341',n=5)
                e=o+main*(r*1.157)+Z*.704
                line(g,[e,e-main*r*.379+Z*.48],.026,'E98B59',n=4)
            r*=.792
        loft(g,[(1.21,.684*r,.684*r),(1.262,.68*r,.68*r),(1.446,.251*r,.251*r)],'F59B51',n=12,origin=o)
        if i%4==0:
            line(g,[o+Z*1.349,o+Z*1.481,o+Z*1.873,o+Z*2.442],[.27,.265,.108,.029],['882635','BA4223','B1935C','564B4B'],n=9)
    rng=random.Random(239)
    for j in range(42):
        x=13.35+j*1.269
        p=V((x,26.399+rng.uniform(-.391,1.41),5.24+rng.uniform(-.075,1.361)))
        high=8.339+.51*sin(3.21*j)-.0058*(x-34)**2
        y=rng.uniform(-.17,.72)
        line(g,[p-Z*27,p-X*.74-Z*3.1,p,p+X*.293+Z*high,p+X*.243+Z*(high+.753)+Y*y],
             [4.88,3.8,2.562,1.744,1.219],['674E3A','815836','C27246','F7AA61','D39759'],n=8)
        for k in (0,1):
            o=p+V((.47 if k else -.29,-1.92,rng.uniform(-2.7,.73)))
            line(g,[o-Z*5,o+Z*2.246,o+X*.272+Z*(high-.621)],
                [.712,.992,.147],rng.choice(['AB643E','B36545','CC7E54','EA9B5E']),n=6)
    for j in range(4):
        p=V((27.29+j*4.12,23.159-.49*sin(j*1.67),10.262+.344*sin(j*2.381)))
        stone_mask(g,p,j,rng)
    for i in range(63):
        p=V((rng.uniform(14,60),rng.uniform(16.6,20.44),rng.uniform(-4.46,.531)))
        r=rng.uniform(1.14,2.516)
        gem(g,p,(r,r*.813,r*.875),rng.choice(['6B8C42','415D38','6B8640','275A41','436B4D']),n=8,h=5)
        if i%4==0:
            line(g,[p-Z*10,p+Z*.51],[.68,.321],'504036',n=7)
            for k in range(6):
                d=V((.91*cos(2.39*k),.915*sin(2.39*k),.435))
                q=p+d*r+Z*.255
                gem(g,q,(.943,.893,.815),rng.choice(['538839','406436','6C9236']),n=7,h=4)
    name='The village • fire ridge'
    old=col.objects.get(name)
    ob=geo_object(col,name,g,'Ridge')
    if old:
        # Keep the linked panorama instances, including their own transforms.
        oldmesh=old.data
        fresh=ob.data
        for group in col.objects:
            if group.type=='MESH' and group.data==oldmesh:group.data=fresh
        bpy.data.objects.remove(ob,do_unlink=True)
        if oldmesh.users==0:bpy.data.meshes.remove(oldmesh)
        fresh.name=name
        return old
    return ob

def open_vista(s):
    """Prune the sightline to the crest. Add a ridge beyond the finishing terrace."""
    co=s.collection.children['01  /  The High Wood']
    if 'Beyond the arch' in s.objects:return
    g=co.objects['Hanging gardens'].data
    for v in g.vertices:
        x,y,z=v.co
        if z>3.169 and y<12.54:v.co.z+=4.05*smooth((x-3.41)/4.3)
    g.update()
    ob=newobj(co,'Beyond the arch',co.objects['The village • fire ridge'].data)
    ob.rotation_euler.z=-pi/2
    ob.scale=(.727,)*3
    ob.location=(31.29,30.47,-1.34)
    # Pin start and finish flagpoles to cross-beams. The braces sit below the running strip.
    geo=newgeo()
    for x in (-28.65,35.9):
        for side in (-1,1):
            line(geo,[(x,0,-.492),(x,side*.574,-.433),(x,side*.891,-.38)],.069,'805532',n=8)
            line(geo,[(x,side*.421,-.472),(x,side*.891,.002)],.047,'78482B',n=6)
    src=geo_object(s.collection.children['02  /  Line 1'],'Flag stays',geo,'Gates')
    for j in range(1,4):
        dest=s.collection.children.get('02  /  Line '+str(j+1))
        if dest:
            o=newobj(dest,'L'+str(j+1)+'_Flag stays',src.data)
            o.location=lane_base(j)
