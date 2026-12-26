"""Layered runner uniforms and custom bind meshes, built at anatomical joint centres."""
def proportions(h):
    width={'heavy':1.26,'standard':1.,'agile':.89}[h['build']]
    return h['heightM']/1.895,width
def mounts(h):
    sc,w=proportions(h)
    return V((0,0,.718)),.098*w,.214*w
def joints(h):
    head,hip,sho=mounts(h)
    bones=[('Path',None,(0,0,0),(0,0,.125)),('Pelvis','Path',(0,0,0),(0,0,.14)),('Spine','Pelvis',(0,0,.14),(0,0,.46)),('Neck','Spine',(0,0,.46),(0,0,.57)),('Head','Neck',(0,0,.57),head),('Slipstream','Head',head+V((-.118,0,.097)),head+V((-.4,0,.12))),('Tailcoat','Spine',(-.117,0,.24),(-.21,0,.038))]
    for s,k in ((1,'.L'),(-1,'.R')):
        a=(0,s*hip,0)
        b=(0,s*hip,-.455)
        c=(0,s*hip,-.91)
        d=(0,s*sho,.445)
        e=(0,s*sho,.13)
        f=(0,s*sho,-.16)
        bones.extend([('Thigh'+k,'Pelvis',a,b),('Calf'+k,'Thigh'+k,b,c),('Sole'+k,'Calf'+k,c,(.17,s*hip,-.967)),('Arm'+k,'Spine',d,e),('Fore'+k,'Arm'+k,e,f),('Hand'+k,'Fore'+k,f,(0,s*sho,-.31)),('Silk'+k,'Head',(-.117,s*.078,.762),(-.4,s*.24,.705)),('Blink'+k,'Head',(.13,.06*s,.684),(.165,.06*s,.684)),('Fingers'+k,'Hand'+k,(0,s*sho,-.231),(0,s*sho,-.316))])
    bones.append(('Loadout','Pelvis',(0,0,0),(0,0,.094)))
    return bones
def make_armature(col,h):
    sc,w=proportions(h)
    armature=bpy.data.armatures.new(h['name']+' • Shinobi')
    rig=newobj(col,h['name'],armature)
    rig['runner']=h['slug']
    rig['source_sheet']=h['no']
    rig['full_name']=h['full']
    rig['rigScale']=sc
    rig['archetype']=h['build']
    rig['style']=h['hair']['shape']
    rig.show_in_front=False
    armature.display_type='STICK'
    activate(rig)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,parent,p,q in joints(h):
        b=armature.edit_bones.new(name)
        b.head=V(p)*sc
        b.tail=V(q)*sc
        if parent:
            b.parent=armature.edit_bones[parent]
            b.use_connect=(b.head-b.parent.tail).length<.00001
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig
def band(g,o,r,d,h,c,w,rot=None,p=.82,n=16):
    return loft(g,[(-h*.5,r*.95,d*.95),(-h*.4,r,d),(h*.4,r,d),(h*.5,r*.94,d*.94)],c,w,n,p,rot,o)
def crease(g,start,n,rows,x,y,width,folds=5):
    """Asymmetric bias-folds in an existing sleeve or trouser shell, in bind space."""
    for row,amount in enumerate(rows):
        if not amount:continue
        for j in range(n):
            key=start+n*row+j
            a,b,z=g['v'][key]
            theta=j*2*pi/n+.15*row+.7*y
            r=sin(folds*theta+.22*sin(row*.77))+.46*cos(9*theta+.79*row)
            scale=1+width*r*amount
            dz=.011*amount*sin(theta*2.08+.57*row)
            g['v'][key]=(x+(a-x)*scale,y+(b-y)*scale,z+dz)
            for k in range(3):g['c'][key*4+k]*=min(1.0,1.008+min(0,.134*r*abs(amount)))
def clothes(g,h):
    a=h['palette']
    sc,w=proportions(h)
    no=h['no']
    shape=h['outfit']
    col=a['cloth']
    ac=a['accent']
    under=a['under']
    skin=a['skin']
    deep='222132'
    shadow=fade(col,.73)
    body='Spine'
    root='Pelvis'
    mixbelt={'Pelvis':.53,'Spine':.47}
    head,hip,sho=mounts(h)
    is_cloud=shape in ('cloud','open')
    pants=col if no==1 else under
    lining=under if no==1 else col
    mid=col
    high=under if no==1 else col
    if no in (25,26):high=skin;mid=skin;lining=skin
    if no==23:high=skin
    if no in (3,10):pants=under
    if no==14:pants=col
    kneecloth=pants if no!=3 else skin
    shin=pants if no not in (3,10,15) else skin
    shoe='2B283A' if no not in (3,9) else ('423541' if no==3 else '683C2B')
    glove=deep if no in (3,4,7,8,27) else skin
    # Profiled waist with a flexible transition ring under the sash.
    gem(g,(-.025,0,.002),(.134,.185*w,.119),pants,root,n=20,h=10,power=.85)
    chest=.14+(w-1)*.056
    first=loft(g,[(-.036,.14,.181*w,-.016,0,lining,root),(.027,.147,.178*w,-.012,0,shadow,root),(.104,.129,.15*w,0,0,lining,root),(.162,.111,.14*w,0,0,mid,mixbelt),(.224,.113,.146*w,.004,0,mid,body),(.33,chest*.98,.176*w,.008,0,high,body),(.395,chest,.194*w,.006,0,high,body),(.45,.113,.202*w,0,0,high,body),(.48,.094,.155*w,0,0,high,body),(.507,.078,.09,0,0,high,body)],col,body,n=24,power=.86)
    mark(g,'hip',range(first+24,first+48))
    # A tapered neck with a warm occlusion gradient below the chin.
    neck='171626' if no in (4,24) else skin
    muscle=1.14 if no in (25,26,30) else (.84 if no in (3,10,15,19) else .94)
    loft(g,[(.432,.089*muscle,.109*muscle,-.015,0,fade(neck,.8)),(.492,.07*muscle,.078*muscle,-.008,0,neck),(.533,.067*muscle,.068*muscle,-.004,0,fade(neck,.97)),(.565,.071*muscle,.071*muscle,.001,0,mix(neck,'511F2C',.21)),(.614,.081*muscle,.081*muscle,.005,0,mix(neck,'401F33',.32))],neck,'Neck',20)
    if no in (25,26):
        bulk=.149 if no==26 else .13
        for sign0 in (-1,1):
            gem(g,(.113,sign0*.103,.371),(.077,bulk*.81,.095),skin,body,n=16,h=9,rot=Rx(.083*sign0),power=.71)
            for j in range(3):
                gem(g,(.107,sign0*.059,.166+.057*j),(.04,.067,.041),skin,body,n=12,h=6,power=.71)
    if no in (3,10,15,19):
        for sign0 in (-1,1):gem(g,(.099,sign0*.061,.348),(.067,.098*w,.093),col,body,n=14,h=8,rot=Rx(.16*sign0))
    for s,k in ((1,'.L'),(-1,'.R')):
        y=s*hip
        leg='Thigh'+k
        calf='Calf'+k
        boot='Sole'+k
        # The outer trousers narrow toward a separate floating patella guard.
        fit=1+(w-1)*.65
        knee={'Thigh'+k:.16,'Calf'+k:.84}
        trouser=pants
        rows=[(-.473,.065,.067,0,y,trouser,leg),(-.429,.079,.075,0,y,trouser,leg),(-.36,.083,.086,0,y,trouser,leg),(-.314,.091,.092,-.008,y,trouser,leg),(-.276,.098,.091,0,y,trouser,leg),(-.207,.105,.093,0,y,trouser,leg),(-.116,.114,.098,-.003,y,trouser,leg),(-.044,.118,.098,0,y,trouser,leg),(.022,.104,.088,0,y,trouser,leg),(.067,.069,.061,0,y,trouser,{leg:.89,root:.11})]
        if no==3:
            # Leave a knee-length gap between shorts and boot.
            rows=[(a,b,c,x0,y0,skin if a<-.284 else pants,q) for a,b,c,x0,y0,tone,q in rows]
            band(g,(-.004,y,-.273),.092,.085,.047,fade(pants,.855),leg,n=18)
        # Fuller pleated trousers for the loose tunics, fitted shorts on Sakura.
        wide=1.126 if no in (2,6,9,11,12,14,25,26,28,29) else 1.032
        if no==3:wide=.93
        first=loft(g,[(z,r*fit*wide,d*fit*wide,x,y,c,wt) for z,r,d,x,y,c,wt in rows],trouser,leg,20,.89)
        crease(g,first,20,[0,.81,.41,1.,.51,.44,.84,.42,.12,0],0,y,.057 if no!=3 else .018)
        mark(g,'thigh'+k,range(first+100,first+120))
        if no in (1,3,4,8,14,15,16,27) and s<0:
            band(g,(0,y,-.258),.108*fit,.099*fit,.125,'E0D2C6',leg,n=18)
            for j in range(4):band(g,(0,y,-.3+.025*j),.11*fit,.101*fit,.003,'92827B',leg,rot=Ry(.046*(-1)**j))
            band(g,(0,y,-.26),.111*fit,.106*fit,.034,'222133',leg)
            gem(g,(0,y-.1*fit,-.26),(.061,.039,.096),'35303C' if no!=27 else '94816C',leg,n=12,h=8,power=.46)
            gem(g,(.008,y-.14*fit,-.228),(.057,.014,.039),'453F4D' if no!=27 else 'BDA690',leg,n=12,h=6,power=.5)
            gem(g,(.012,y-.153*fit,-.228),(.009,.004,.009),'B3ACAE',leg,n=7,h=4)
        first=gem(g,(0,y,-.455),(.082*fit,.079*fit,.086*fit),kneecloth,calf,n=16,h=10)
        mark(g,'knee'+k,range(first+80,first+96))
        loft(g,[(-.954,.048,.052,0,y,shoe),(-.887,.056,.055,0,y,shoe),(-.774,.059,.059,-.003,y,shoe if no==3 else shin),(-.625,.08*fit,.074*fit,-.011,y,shoe if no==3 else shin),(-.554,.073*fit,.067*fit,-.006,y),(-.491,.066,.071,0,y),(-.42,.054,.056,0,y)],shin,calf,16)
        if no in (13,17):
            for j in range(6):
                v=.083+.006*j
                band(g,(-.008,y,-.821+.05*j),v,v,.075,fade(ac,.93+.065*(j%2)),calf,rot=Ry((-1)**j*.04),p=.88)
            for j in range(8):
                r=2*pi*j/8
                line(g,[(-.008+cos(r)*v,y+sin(r)*v,z) for z,v in ((-.829,.082),(-.694,.1),(-.554,.112))],.002,'BE5E2A',calf,n=5)
        elif no==3:
            loft(g,[(-.904,.048,.053),(-.851,.064,.061),(-.778,.053,.058),(-.646,.074,.072,-.009),
                    (-.59,.08,.074,-.012),(-.546,.074,.068,-.006)],shoe,calf,18,origin=(0,y,0))
            band(g,(-.007,y,-.565),.086,.081,.057,'5A4850',calf)
            band(g,(-.007,y,-.59),.086,.082,.009,'332434',calf)
            band(g,(-.001,y,-.859),.064,.061,.027,'523D45',calf)
        elif no==25 or no==30:
            band(g,(0,y,-.731),.091,.082,.254,'E4DBD4',calf)
            if no==25:
                for j in (-1,1):gem(g,(.077,y+j*.039,-.725),(.012,.017,.108),'7C1932',calf,n=9,h=5,power=.53)
            else:
                for j in range(18):
                    t=j*2.39
                    gem(g,(.086*cos(t),y+.08*sin(t),-.827+.019*(j%11)),(.021,.017,.026),'312A37',calf,n=7,h=4)
        elif no not in (1,2,10,14,15,16,26):
            for j in range(6):
                rad=(.065+j*.0041)*fit
                cloth='DED5D0' if no!=9 else '61596A'
                band(g,(-.004,y,-.85+j*.034),rad,rad,.036,fade(cloth,.91+.08*(j%2)),calf,rot=Ry(.057*(-1)**j),n=14)
        if no in (1,10,14,15,26):
            hem=-.748 if no in (1,26) else -.729
            loose=.95 if no==15 else 1.03
            profile=[(hem,.067,.071,.79),(hem+.017,.076,.075,.99),(hem+.034,.074,.073,.92),(hem+.042,.092,.084,.81),(hem+.063,.102,.097,1.0),(-.636,.094,.091,.94),(-.589,.099,.098,.995),(-.513,.093,.092,1.0),(-.491,.088,.093,.87),(-.451,.094,.091,1.),(-.426,.081,.087,.99),(-.403,.064,.071,.9)]
            if no in (10,15):profile=[(-.666+(z+.729)*.807,r,d,c) for z,r,d,c in profile]
            first=loft(g,[(z,r*fit*loose,d*fit*loose,-.008,y,fade(pants,c)) for z,r,d,c in profile],pants,calf,n=20)
            crease(g,first,20,[0,.08,.318,.57,1.1,.71,.36,.78,.85,.58,.39,0],-.008,y,.092)
        if no in (10,15):
            band(g,(-.002,y,-.864),.062*fit,.061*fit,.045 if no==15 else .024,shoe,calf)
        if no in (1,2,4,8,12,14,16,26,27):
            band(g,(-.003,y,-.841),.073*fit,.072*fit,.12,shoe,calf)
            band(g,(-.003,y,-.794),.074*fit,.073*fit,.01,'403949',calf)
        if no==9:
            for j in range(7):
                for way in (-1,1):
                    path=[]
                    for m in range(13):
                        f=m/12
                        ang=2*pi*j/7+way*f*2.15
                        rad=(.067+.023*f)*fit
                        path.append((-.004+rad*cos(ang),y+rad*sin(ang),-.856+.182*f))
                    line(g,path,.0016,'302F3E',calf,n=4)
        # Flexible trail boot with an actual flat, bevelled sole.
        start=loft(g,[(-1,.132,.061,.059,y),(-.991,.14,.068,.059,y),(-.967,.14,.068,.059,y),(-.96,.135,.064,.059,y)],'23222E' if no!=9 else '895736',boot,20,.62)
        mark(g,'sole'+k,range(start,start+20))
        loft(g,[(-.961,.134,.065,.037,y,shoe),(-.948,.132,.063,.035,y,shoe),(-.925,.125,.061,.027,y,shoe),(-.903,.093,.058,.021,y,lining),(-.879,.061,.058,.002,y,shoe),(-.857,.057,.055,0,y,shoe)],deep,boot,16,.76)
        for j in range(5):
            p=(j-2)*.021*s
            gem(g,(.178-abs(j-1)*.004,y+p,-.943),(.023-.0013*j,.012,.014),skin,boot,n=8,h=5)
        band(g,(.128,y,-.928),.022,.066,.048,shoe,boot,Ry(.51),p=.77,n=14)
        y=s*sho
        arm='Arm'+k
        fore='Fore'+k
        palm='Hand'+k
        fist='Fingers'+k
        sleeveless=no in (3,25,26,30)
        sleeve=skin if sleeveless else (under if no in (1,4,6,8,11,16,17,27,28,29) else col)
        if no==15:sleeve=ac
        if no==10:sleeve=ac
        if no in (2,27):sleeve=skin
        cap=(col if no==2 else under) if no in (2,27) else sleeve
        bulk=1.23 if no in (25,26,30) else (.84 if no==3 else 1.)
        # The clavicle and deltoid meet in a long sloping yoke, articulated below the seam.
        ns=1.13 if no in (26,25,30) else (.82 if no==3 else 1.)
        coat=col if no in (2,3,7,10,15,16,27) else sleeve
        if no==3:coat=skin
        if no==10:coat=ac
        if no==27:coat=under
        if no not in (6,28,29):
            n1={'Spine':.925,arm:.075}
            n2={'Spine':.855,arm:.145}
            shoulder_start=loft(g,[(.048*w,.092,.064,.001,-s*.452,high,body),(.088*w,.101,.078,0,-s*.431,high,body),(.137*w,.11,.08,0,-s*.42,coat,body),(.18*w,.102*ns,.083,0,-s*.413,coat,body),(.218*w,.081*ns,.078*ns,0,-s*.405,coat,n1),(.246*w,.061*ns,.051*ns,0,-s*.402,coat,n2),(.259*w,.03*ns,.022,0,-s*.402,coat,n2)],coat,body,n=18,rot=Rx(-s*pi/2))
            # Blend the shoulder slope into the upper arm along the yoke.
            for j in range(7):
                amount=[.045,.058,.103,.143,.163,.19,.207][j]
                if no in (25,26,30):amount*=.53
                for m in range(18):
                    index=shoulder_start+18*j+m
                    px,py,pz=g['v'][index]
                    g['v'][index]=(px*(1.-amount*.44),py,pz-(pz-.386)*amount)
        first=gem(g,(0,y,.432),(.089*fit*bulk,.086*fit*bulk,.063*ns),cap,arm,n=16,h=10)
        mark(g,'shoulder'+k,range(first+80,first+96))
        b=fit*bulk
        loft(g,[(.095,.043*b,.042*b,0,y,sleeve),(.154,.063*b,.061*b,0,y,sleeve),(.221,.067*b,.064*b,0,y),(.283,.079*b,.076*b,.009,y),(.354,.078*b,.078*b,0,y),(.409,.08*b,.079*b,0,y),(.471,.061*b,.065*b,0,y)],cap,arm,16)
        if not sleeveless:
            rad=.088*fit if not is_cloud else .115*fit
            tone=col if no==2 else (under if no==27 else sleeve)
            loose=no in (2,9,10,11,14,19,23,27) or is_cloud
            rim=.164 if loose else .128
            form=[(rim,.981,.79),(rim+.011,1.15,.84),(rim+.041,1.22 if loose else 1.097,1.0),(.227,.991,.93),(.278,1.041,.992),(.377,1.008,1.0),(.417,1.001,1.0),(.46,.912,1.0),(.482,.68,.985),(.489,.36,.929)]
            first=loft(g,[(z,rad*size,rad*size*.982,0,y,fade(tone,t)) for z,size,t in form],tone,arm,18)
            crease(g,first,18,[0,.38,.72,.72,.38,.26,.23,.17,.13,0],0,y,.066,4)
        first=gem(g,(0,y,.13),(.069*b,.068*b,.07*b),sleeve,fore,n=16,h=8)
        mark(g,'elbow'+k,range(first+64,first+80))
        loft(g,[(-.162,.032,.032,0,y),(-.122,.046*b,.041*b,0,y),(-.047,.048*b,.049*b,0,y),(.054,.065*b,.058*b,0,y),(.144,.056*b,.051*b,0,y)],skin,fore,14)
        if not sleeveless and no not in (2,9,13,16,17,27):
            # Flared Akatsuki sleeves, close knit cuffs on the jackets.
            flare=.141 if is_cloud or no in (10,14) else .055
            cuff=-.084 if is_cloud or no in (4,8,14,15) else -.127
            if (is_cloud or no in (10,14)) and s<0:
                flare=.118
                cuff=-.043
            sp=.102 if is_cloud else .083
            form=[(cuff,flare,.755),(cuff+.016,flare*1.021,.858),(cuff+.032,flare*.991,.958),(cuff+.047,flare*1.1 if not is_cloud else flare*.994,1.),(min(.026,cuff+.068),(flare+.091)*.52,.953),(.046,sp*.966,.993),(.088,sp*1.02,1.),(.111,sp*.94,.88),(.135,sp*1.008,.985),(.168,sp*.931,.884),(.183,sp*.801,.91)]
            first=loft(g,[(z,r*b,r*b*.982,0,y,'671B2A' if is_cloud and z==cuff else fade(sleeve,shade)) for z,r,shade in form],sleeve,fore,18)
            crease(g,first,18,[0,.21,.23,.54,.91,.47,.77,.71,.54,.21,0],0,y,.063)
        if no in (9,16):
            band(g,(0,y,-.03),.064,.061,.232,'625966',fore,n=16)
            for j in range(7):
                for sign0 in (-1,1):
                    path=[]
                    for m in range(13):
                        t=m/12
                        a0=2*pi*j/7+sign0*t*2.337
                        path.append((.065*cos(a0),y+.062*sin(a0),-.141+.222*t))
                    line(g,path,.00155,'2F2C3B',fore,n=4)
        if no in (2,3,4,8,13,16,17,27):
            for j in range(6):
                z=-.134+j*.036
                rad=(.047+j*.0043)*fit
                c='E1D9CE' if no in (13,17) else ('4D4755' if no==16 else deep)
                if no==3 and j>=3:c='D8989E'
                band(g,(0,y,z),rad,rad*.97,.041,fade(c,.92+.08*(j%2)),fore,Ry(.07*(-1)**j),n=12)
        # Flattened glove: the -X side becomes the load surface during the vault.
        gem(g,(0,y,-.194),(.035,.058,.064),glove,palm,n=12,h=8,power=.69)
        start=loft(g,[(-.239,.017,.041,.019,y),(-.21,.021,.049,.018,y),(-.175,.017,.041,.019,y)],glove,palm,12,.5)
        mark(g,'palm'+k,[start-54])
        for j in range(4):
            tip=-.319+abs(j-1)*.009+.01*(j==3)
            yy=y+(j-1.5)*.026
            line(g,[(.005,yy,-.226),(.011,yy,-.261),(.017,yy,tip+.009),(.017,yy,tip)],[.015,.014,.011,.003],[glove,glove,skin,skin],[palm,fist,fist,fist],7)
        line(g,[(.004,y-s*.038,-.18),(.012,y-s*.064,-.212),(.023,y-s*.071,-.247)],[.021,.019,.011],[glove,glove,skin],palm,n=8)

def component(rig,h,label,builder,material='Costume'):
    g=newgeo()
    if label=='Face':portrait(g,h)
    if label=='Costume':clothes(g,h)
    if label=='Uniform':wardrobe(g,h)
    if label=='Gear':gear(g,h)
    if not g['v']:return None
    sc,w=proportions(h)
    return geo_object(rig.users_collection[0],h['name']+'_'+label,g,material,rig,sc)
def hair_piece(rig,h,locks):
    sc,w=proportions(h)
    g=newgeo()
    hairstyle(g,h,locks,mounts(h)[0])
    ob=geo_object(rig.users_collection[0],h['name']+'_HairMesh',g,'HairMesh',rig,sc)
    ob['HairMeshVersion']='1.2.0'
    ob['locks']=len(locks)
    ob['source']='references/hairmesh/'+h['slug']+'.hairmesh'
    return ob
def portrait(g,h):facial(g,h,mounts(h)[0])
def character(h,locks):
    col=makecol(bpy.context.scene,'Runner  /  '+h['name'])
    rig=make_armature(col,h)
    component(rig,h,'Costume',clothes)
    component(rig,h,'Face',portrait,'Face')
    hair_piece(rig,h,locks)
    component(rig,h,'Uniform',wardrobe)
    component(rig,h,'Gear',gear)
    rig.select_set(False)
    return rig
