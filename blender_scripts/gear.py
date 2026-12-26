"""Race-fastened equipment on named bones, modelled from the attached sheets."""
def gear(g,h):
    no=h['no']
    a=h['palette']
    col=a['cloth']
    ac=a['accent']
    under=a['under']
    sc,w=proportions(h)
    root='Pelvis'
    body='Spine'
    iron='484452'
    steel='C2BEC6'
    dark='1A1824'
    red='9E292C'
    gold='D5A452'
    ivory='EFDED1'
    finish_garments(g,h)
    if no in (1,4,8,16,27):
        p=V((-.159,.064,.036))
        gem(g,p,(.069,.104,.081),'766253',root,14,8,power=.59)
        gem(g,p+V((-.056,0,.03)),(.024,.108,.053),'AD9580',root,12,7,power=.5)
        for side in (-1,1):
            gem(g,p+V((-.082,side*.054,.017)),(.008,.01,.01),steel,root,7,5)
    if no in (6,28,29):
        for s in (-1,1):
            k='.L' if s>0 else '.R'
            y=s*.214*w
            if no==6:
                band(g,(0,y,-.077),.054,.054,.138,'302434','Fore'+k,p=.72)
                for j in range(3):band(g,(0,y,-.117+.031*j),.055,.055,.009,'191827','Fore'+k)
            for j in range(2):
                c=V((.15,s*.12,.391+j*.027))
                line(g,[c+Y*.018,c-Y*.018],.006,gold if no==6 else iron,body,n=5)
    if no==26:
        # Gold feline seal, sculpted brow, muzzle, ears and two small fangs.
        p=V((.178,0,.073))
        gem(g,p,(.026,.082,.067),'86552F',root,12,7,power=.66)
        arc(g,p+X*.016,Y*.079,Z*.067,gold,.009,root)
        for s in (-1,1):
            gem(g,p+V((.027,s*.047,.047)),(.017,.029,.029),gold,root,8,5,Rx(.43*s),.62)
            gem(g,p+V((.037,s*.03,.024)),(.011,.037,.011),'EAC576',root,9,5,Rx(.34*s))
            gem(g,p+V((.039,s*.029,.009)),(.007,.018,.008),dark,root,8,5,Rx(.33*s))
            gem(g,p+V((.037,s*.016,-.009)),(.016,.022,.012),gold,root,9,5)
            line(g,[p+V((.038,s*.026,-.013)),p+V((.044,s*.019,-.044))],[.008,.001],'F0C770',root,n=6)
            y=s*.214*w
            bone='Fore.L' if s>0 else 'Fore.R'
            for j in range(3):
                z=-.115+j*.081+(.034 if s<0 else 0)
                r=.084+j*.008
                band(g,(0,y,z),r,r,.081,'BA8845',bone,p=.92,n=16)
                band(g,(0,y,z),r+.004,r+.004,.069,'DCAD60',bone,p=.94,n=16)
                for m in range(6):
                    t=m*pi/3
                    gem(g,((r+.005)*cos(t),y+(r+.005)*sin(t),z),(.013,)*3,'FFDC89',bone,n=8,h=5)
        gem(g,p+X*.051,(.009,.013,.008),'472A21',root,n=7,h=5)

    if no in (2,27):
        # Sasuke's sword is carried horizontally at the hip. Shisui's short blade rests diagonally.
        origin=V((-.217,0,.112 if no==2 else .129))
        axis=V((0,.98,.15 if no==2 else .823)).normalized()
        if no==27:
            axis.y*=-1
            origin.y=-.078
            origin.z=.054
        bone='Loadout' if no==27 else root
        for sign0 in (-1,1):
            q=origin+axis*(.173*sign0)
            line(g,[q,q+X*.079],[.055,.046],'422F31',bone,n=8)
        line(g,[origin+axis*j for j in (-.689,-.662,.326,.355,.561,.59)],[.032,.033,.031,.023,.023,.026],[steel,dark,dark,steel,iron,steel],bone,n=10)
        for k in range(7):
            t=.366+k*.029
            line(g,[origin+axis*t,origin+axis*(t+.014)],.0265,'DBD1BF' if no==27 else '27222C',bone,n=8)
        if no==27:
            line(g,[(.085,-.133,.456),(.174,-.049,.332),(.164,.052,.223),(.111,.129,.125)],.028,'38313A',body,n=8)
    if no==3:
        # Medical supplies, red wrist clasp and back symbol.
        gem(g,(-.138,-.074,.039),(.047,.071,.061),'514353',root,n=9,h=6,power=.46)
        arc(g,(-.146,0,.344),Y*.069,Z*.069,'F9EAE2',.012,body)
        for side in (-1,1):
            band(g,(0,side*.174,.092),.073,.07,.058,'E8ABB0','Fore.L' if side>0 else 'Fore.R')
    if no==4:
        # Orange paperback in a waist sling, white page block between both covers.
        q=V((-.109,-.173,.088))
        for j,c in ((0,'CF5B22'),(.007,'FFEBC5'),(.014,'FF872D')):
            gem(g,q-Y*j,(.061,.006,.094),c,'Loadout',10,6,Ry(-.18),.32)
        # A foil motif and stitching on the orange dust cover.
        for j in (-1,1):
            line(g,[q+Ry(-.18)@V((x,-.021,j*.063)) for x in (-.052,.052)],.0024,'A52D23','Loadout',n=5)
        arc(g,q-Y*.022,X*.027,Z*.027,'FFE19D',.0036,'Loadout')
        line(g,[q-Y*.023+V((.016*cos(j*.46),0,.017*sin(j*.46))) for j in range(13)],.0025,'FFF4E1','Loadout',n=5)
        gem(g,q+Ry(-.18)@V((-.059,-.007,0)),(.008,.015,.095),'B03B24','Loadout',n=10,h=6,rot=Ry(-.18),power=.43)
    if no in (5,10,23):
        if no==23:protector(g,(.099,0,.52),'spring',body,.774)
        for s in (-1,1):
            line(g,[(.036,.094*s,.477),(.143,.069*s,.409),(.176,.028*s,.356),(.177,0,.334)],.005,steel,body,n=6)
        if no==23:
            p=V((.178,0,.309))
            arc(g,p,Y*.039,Z*.039,steel,.0045,body)
            line(g,[p+Y*y+Z*z for y,z in ((-.031,.021),(.031,.021),(0,-.031),(-.031,.021))],.0042,steel,body,n=6)
        else:
            for j in range(3 if no==5 else 1):
                gem(g,(.178,(j-1)*.041 if no==5 else 0,.337+.014*abs(j-1)),(.009,.013,.022),'68999B' if no==10 else iron,body,8,6)
    if no==8:
        p=V((-.122,-.167,.061))
        line(g,[p+Z*z for z in (-.227,-.101,.062,.107)],[.001,.032,.011,.014],[steel,iron,'B48B45',dark],'Loadout',n=7)
        for s in (-1,1):line(g,[p-Z*.113,p-Z*.104+Y*s*.054,p-Z*.157+Y*s*.057],[.024,.016,.001],iron,'Loadout',n=5)
        arc(g,p+Z*.135,X*.03,Z*.03,iron,.008,'Loadout')
        line(g,[(.152,-.089,.413),(.16,.089,.413)],.012,red,body,n=6)
    if no==9:
        p=V((-.229,0,.176))
        line(g,[p+Y*d for d in (-.459,-.421,-.377,-.323,-.235,.235,.323,.377,.421,.459)],[.078,.081,.138,.14,.14,.14,.14,.138,.081,.078],[iron,dark,ivory,'B6A892',red,red,'AA9285',ivory,dark,iron],'Loadout',n=24)
        for s in (-1,1):
            path=[p+Y*s*.18,(-.159,.132*s,.431),(.016,s*.164,.49),(.13,s*.151,.414),(.128,.152*s,.18)]
            line(g,path,.026,'D3A055',body,n=10)
            for k in range(7):
                q=V(path[-2]).lerp(V(path[-1]),k/7)
                gem(g,q,(.031,.029,.028),'BC8846',body,n=7,h=4)
    if no==11:
        # Silk knot at the centre of the paired rope loops and two twisted tails.
        p=V((-.199,0,.117))
        gem(g,p,(.073,.092,.068),ac,root,n=12,h=8,power=.72)
        for side in (-1,1):
            for strand in range(3):
                path=[]
                for j in range(31):
                    t=j/30
                    theta=t*pi*8+strand*pi*2/3
                    path.append(p+V((-.119*t+.014*cos(theta),side*.085*t+.014*sin(theta),-.233*t)))
                line(g,path,.016,fade(ac,.88+.13*strand),root,n=5)
    if no==12:
        p=V((-.351,.043,.131))
        turn=Rx(-.431)
        for j in (0,1):
            centre=p+turn@Z*(-.159+.328*j)
            r=.246-.045*j
            gem(g,centre,(r,r,r*1.12),'C4945F','Loadout',n=20,h=12,rot=turn)
            for s in (-1,1):
                x=centre+turn@Y*(s*r)
                square=[(-.089,-.05),(.089,-.049),(.089,.053),(-.089,.053),(-.089,-.05),(-.043,-.05),(-.043,.012),(0,.012),(0,-.049),(.043,-.049),(.043,.012)]
                line(g,[x+turn@V((a,.001*s,b)) for a,b in square],.011,'362728','Loadout',n=5)
        band(g,p,.176,.177,.083,'573628','Loadout',turn,p=.95,n=22)
        cap=p+turn@Z*.397
        line(g,[cap-turn@Z*.09,cap+turn@Z*.016,cap+turn@Z*.067],[.082,.071,.061],['B38355','845638','785038'],'Loadout',n=14)
    if no in (12,22):
        path=[(-.211,.113,.342),(-.009,.143,.504),(.116,.127,.459),(.161,.092,.408),(.19,.035,.317),
              (.183,-.032,.245),(.166,-.089,.172),(.126,-.148,.109),(-.023,-.201,.089),(-.219,-.079,.132)]
        span=V((.003,.039,-.033))
        ribbon(g,path,span,'94654A',body)
        for j in (-1,1):line(g,[V(p)+span*j for p in path],.0037,'482E2B',body,n=5)
        gem(g,(.167,.092,.408),(.009,.058,.021),steel,body,11,6,Rx(-.614),.52)
        gem(g,(.176,.092,.408),(.008,.04,.011),'563F32',body,9,6,Rx(-.614),.52)
    if no in (7,13,14,15,16,17):
        ps=[(-.087,-.134,.115),(-.172,-.164,.144),(-.294,-.201,.12),(-.388,-.215,.107)]
        if no in (13,17):ps=[(x,y+.311,z) for x,y,z in ps]
        ribbon(g,ps,(0,.021,.017),under if no!=14 else ac, [root,root,'Tailcoat','Tailcoat'])
        band(g,(-.113,-.132,.108),.052,.053,.041,'8D7970',root,n=12)
    if no in (5,7,18,19,20,21,22,23,24):
        # Akatsuki ring and a small bezel at each selected finger joint.
        k=1 if no in (20,21,23,24) else -1
        x=V((.011,k*.214*w+(no%4-1.5)*.026,-.254))
        finger='Fingers.L' if k>0 else 'Fingers.R'
        band(g,x,.019,.019,.018,steel,finger,n=10)
        gem(g,x-X*.017,(.006,.009,.009),red,finger,7,4)
        if no in (18,24):
            for side in (-1,1):
                bone='Fore.L' if side>0 else 'Fore.R'
                for j in range(4):
                    gem(g,(.01,side*(.214*w+.059),-.133+j*.022),(.009,.009,.009),dark,bone,n=7,h=4)
    if no in (19,20):
        # A folded butterfly and a clay dove clip onto the red sash in flight.
        p=V((.109,.16,.152))
        bone='Loadout'
        shade='E8E2DF' if no==19 else 'F5ECE3'
        for sig in (-1,1):
            u=V((.044,.052,.098*sig))
            v=V((-.033,.024,.077*sig))
            if no==19:
                m=p+V((.026,.018,.034*sig))
                polygon(g,[p,m,p+u],shade,bone)
                polygon(g,[p+u,p+v,p],'D0D1DF',bone)
                polygon(g,[p,p+v,p+V((-.066,.054,.084*sig))],shade,bone)
                line(g,[p+v,p,p+u],.0017,'9893AD',bone,n=5)
                line(g,[p+X*.025,p+X*.047+Y*.018+Z*.019*sig],.0028,'58536C',bone,n=4)
            else:
                polygon(g,[p+X*.039,p-X*.041,p+X*.053+Z*sig*.123+Y*.077],shade,bone)
                polygon(g,[p-X*.041,p-X*.063+Z*sig*.087+Y*.046,p+X*.053+Z*sig*.123+Y*.077],'B2ABB2',bone)
        if no==20:
            gem(g,p,(.075,.028,.021),shade,bone,n=9,h=6)
            line(g,[p+X*.041,p+X*.082+Y*.035,p+X*.108+Y*.043],[.022,.026,.004],shade,bone,n=6)
            gem(g,p+X*.081+Y*.035,(.021,)*3,shade,bone,n=10,h=6)
        else:
            gem(g,p,(.037,.005,.009),'9898A6',bone,n=8,h=6)
    if no==21:
        for j in range(4):
            q=V((.008,.214*w+.026*(j-1.5),-.272))
            line(g,[q,q+V((.057,j*.028,-.081)),q+V((.092,.069,-.143))],.0014,'96C9D0','Fingers.L',n=4)
    if no==22:
        # Samehada: a wrapped asymmetric tapered blade and offset pommel.
        p=V((-.29,.074,.094))
        axis=V((.031,-.74,.61)).normalized()
        line(g,[p+axis*k for k in (-.969,-.828,-.496,.269,.432,.474,.791)],[.039,.146,.189,.146,.079,.03,.029],['918174','D4C1A7','DBCCB8','C6B9A7','89715D','5C4438','896441'],'Loadout',n=17)
        for j in range(23):
            f=j/22
            u=-.888+1.251*f
            r=.197-.074*abs(2*f-1)**2
            q=p+axis*u
            line(g,[q-axis*.031,q+axis*.031],[r,r*.981],['C7BBA9','E5DACA'] if j%2 else ['B9AD9B','E1D2BF'],'Loadout',n=14)
        gem(g,p+axis*.819,(.051,)*3,'BAB9B8','Loadout',11,6)
        for j in (-1,1):gem(g,p+axis*.819+V((-.043,.017*j,0)),(.008,.009,.011),dark,'Loadout',n=6,h=4)
    if no==23:
        axis=V((.041,-.887,.52)).normalized()
        p=V((-.243,-.048,-.032))
        across=V((0,.52,.887))
        line(g,[p-axis*.926,p-axis*.568,p+axis*.27,p+axis*.974],[.021,.021,.025,.031],[steel,'433038',dark,'66202D'],'Loadout',n=10)
        for j in range(3):
            q=p+axis*(.872-.172*j)
            line(g,[q-axis*.071,q+axis*.071],.041,steel,'Loadout',n=10)
            r=.527-.081*j
            sample=[q+across*r*(k/11)+axis*(.042*(k/11)-.187*(k/11)**3) for k in range(12)]
            ribbon(g,sample,[axis*(.067*(1-(k/11)**3)) for k in range(12)],'A52836','Loadout')
            line(g,[a-axis*(.065*(1-(k/11)**3)) for k,a in enumerate(sample)],.008,'CFCCD3','Loadout',n=5)
    if no==25:
        for j in range(7):
            f=(j-3)/3
            q=V((-.249,.286*f,.261))
            axis=V((-.185,.546*f,.832)).normalized()
            line(g,[q+axis*t for t in (-.55,.063,.101,.138,.401,.421)],[.029,.03,.073,.03,.029,.026],[dark,iron,gold,red,red,'ECB267'],root,n=8)
            for k in range(6):
                d=q+axis*(.155+k*.042)
                line(g,[d,d+axis*.01],.031,'6A212B',root,n=7)
        for j in range(2):
            c=V((.167,.069,.083))
            line(g,[c+V((.024*sin(i*.81+j),.016*cos(i*.81+j),-.025*i)) for i in range(12)],.018,ivory,root,n=6)
    if no==29:
        rng=random.Random(2929)
        for k in range(47):
            t=.39+5.51*k/46
            p=V((.125*cos(t)-.008,.294*sin(t),.446-.032*rng.random()))
            direction=V((.151*cos(t),.158*sin(t),rng.uniform(-.054,.031)))
            line(g,[p,p+direction*.653,p+direction],[.056,.042,.001],['B7B6C0','F6F1EA','DAD8DE'],body,n=6)
    if no==30:
        executioner(g,h)
def executioner(g,h):
    # Broad sword with a real ring cutout and a descending semicircular bite.
    p=V((-.267,0,.048))
    u=V((0,.821,-.571)).normalized()
    v=V((0,.571,.821)).normalized()
    def pos(t,z,x):return p+u*t+v*z+X*x
    body='Loadout'
    line(g,[pos(t,0,0) for t in (-.862,-.84,-.386,-.352)],[.035,.029,.031,.035],['727382','211F2B','343039','AAAABA'],body,n=10)
    for j in range(10):
        d=-.833+.044*j
        line(g,[pos(d,0,0),pos(d+.021,0,0)],.034,'C0B9AF',body,n=8)
    line(g,[pos(-.328,-.191,0),pos(-.328,.191,0)],.041,'49454F',body,n=9)
    # Subdivide blade into strips to leave the cutouts open on both sides.
    samples=sorted(set([-.321,-.265,.506,.699,.773,.799]+[-.064-.1*cos(pi*i/18) for i in range(19)]+[.608-.068*cos(pi*i/18) for i in range(19)]))
    def border(t):
        curve=max(0,1-((t+.064)/.101)**2)**.5
        cut=max(0,1-((t-.608)/.068)**2)**.5
        return (-.143,.143-.132*curve-.201*smooth((t-.698)/.102),.068*cut)
    for a,b in zip(samples,samples[1:]):
        lo,hi,c=border(a)
        lo2,hi2,d=border(b)
        for s in (-1,1):
            x=s*.018
            def slab(y0,y1,t0,t1,tone):
                polygon(g,[pos(a,y0,x),pos(b,y1,x),pos(b,t1,x),pos(a,t0,x)],tone,body)
            if a>=.53999 and b<=.67601:
                slab(lo,lo2,-c,-d,'82818B');slab(c,d,hi-.029,hi2-.029,'888792')
                for k in (-1,1):
                    polygon(g,[pos(a,c*k,x),pos(b,d*k,x),pos(b,d*k,-x),pos(a,c*k,-x)],'3B3544',body)
            else:slab(lo,lo2,hi-.029,hi2-.029,'807F8A')
            slab(hi-.029,hi2-.029,hi,hi2,'DDD9D5')
            y0,y1=(lo,lo2) if s<0 else (hi,hi2)
            polygon(g,[pos(a,y0,x),pos(a,y0,-x),pos(b,y1,-x),pos(b,y1,x)],'49444F',body)


def finish_garments(g,h):
    """Garment overlaps, hand-set pleats, clasps, wraps and trim by page number."""
    no=h['no']
    a=h['palette']
    col,ac,under=a['cloth'],a['accent'],a['under']
    sc,w=proportions(h)
    spine='Spine'
    root='Pelvis'
    steel='BEC0B6'
    shade='252332'
    for s,k in ((1,'.L'),(-1,'.R')):
        arm='Arm'+k
        fore='Fore'+k
        leg='Thigh'+k
        calf='Calf'+k
        y=.214*w*s
        # Reinforcement stitching inside the upper edges and over the calves.
        if no in (1,4,8,14,15,16,27):
            r=.083*(1+.4*(w-1))
            for j in range(2):
                at=.209+.044*j
                line(g,[(r*.88,y+s*.012,at+.049),(r*1.092,y+s*.029,at+.028),
                        (r*.61,y+s*.081,at-.008),(0,y+s*r*1.106,at-.019)],
                     [.0005,.005,.0046,.00051],fade(under if no not in (14,15) else a['cloth'],.62),arm,n=5)
        if no in (1,2,4,8,14,15,16,27,6,26,28,29):
            y1=s*.098*w
            r=.108*(1+.75*(w-1))*(1.09 if no in (2,6,14,26,28,29) else 1.)
            for j in range(2):
                z=-.123-.071*j
                line(g,[(r*.991,y1,z+.021),(r*.964,y1+.039*s,z+.002),(r*.727,y1+.072*s,z-.016),(r*.46,y1+.091*s,z-.027)],
                     [.0002,.0052,.0048,.00034],fade(col if no in (1,14) else under,.711),leg,n=5)
        if no in (2,8,9,10,26):
            color='F3E2CC' if no==8 else ('A13730' if no==9 else ('445938' if no==10 else col))
            # The large lapel on the open-front tunics wraps back over the neckline.
            if no in (2,8):
                edge=[(-.119,.092*s,.456),(-.073,.143*s,.508),(.036,.16*s,.539),(.139,.134*s,.465),(.153,.089*s,.366)]
                across=[(0,.039*s,.056),(0,.048*s,.049),(.014,.054*s,.027),(.028,.038*s,-.01),(.011,.013*s,-.009)]
                ribbon(g,edge,across,color,spine)
                line(g,[V(p)-V(q) for p,q in zip(edge,across)],.0052,fade(color,.68),spine,n=5)
            if no==2:
                p=[(.089,.092*s,.476),(.149,.079*s,.425),(.153,.052*s,.354),(.154,.002*s,.222),(.129,.038*s,.147)]
                ribbon(g,p,[(.011,.033,0),(.021,.029,0),(.018,.014,0),(.012,.009,0),(.002,.013,0)],col,spine)
                for j in (0,1):
                    line(g,[(.144,.081*s,.21-.063*j),(.129,.111*s,.234-.074*j),(.081,.151*s,.289-.077*j)],
                         [.0007,.008,.0013],fade(col,.732),spine,n=5)
            if no==8:
                # The white cloak has its own flared upper sleeve over the dark uniform.
                loft(g,[(.238,.119,.124,0,y,fade(color,.753)),(.256,.13,.129,0,y),
                        (.309,.119,.119,0,y),(.407,.103,.106,0,y),(.471,.092,.098,0,y),(.49,.069,.081,0,y)],
                     color,arm,18,.89)
                line(g,[(.071,s*.17,.458),(.145,s*.164,.362),(.151,s*.141,.233),(.131,s*.169,.083)],
                     .007,fade(color,.708),spine,n=5)
            if no in (8,9,10,26):
                rad=.168 if no!=26 else .211
                path=[(.063,s*.146*w,.466),(.134,s*.15*w,.392),(rad,s*.128*w,.297),
                      (.164,s*.119*w,.18),(.139,s*.139*w,.088),(.116,s*.158*w,.022)]
                if no==9:path[1]=(.147,s*.161,.401)
                if no==10:path[1]=(.146,s*.151,.419)
                widths=[(.009,.058,0),(-s*.024,.068,.017),(-s*.024,.059,.013),
                        (-s*.016,.066,0),(-s*.024,.068,0),(-s*.029,.061,0)]
                if no==26:widths=[(x,y0*.77,z) for x,y0,z in widths]
                ribbon(g,path,widths,color,spine)
                line(g,[V(p)-V(r)*s for p,r in zip(path,widths)],.0046,fade(color,.65),spine,n=6)
                tab=[(.111,.139*s*w,.064),(.156,.151*s*w,-.03),(.149,.186*s*w,-.16),(.134,.226*s*w,-.286),(.039,.281*s*w,-.444)]
                if no==9:tab=[(x+.032,s0,z+.041) for x,s0,z in tab]
                if no==10:tab=[(x-.039,s0,z) for x,s0,z in tab]
                if no==26:tab=[(x-.028,s0*.981,z*.971) for x,s0,z in tab]
                tab=[(x-.052*(i/4)**2,s0*(1.-.088*(i/4)**2),z+.025*(i/4)**2) for i,(x,s0,z) in enumerate(tab)]
                delta=[(.012,.063,.024),(.019,.074,.022),(.028,.087,.013),(.04,.102,.016),(.049,.108,.054)]
                ribbon(g,tab,delta,color,leg)
                line(g,[V(p)-V(q)*s for p,q in zip(tab,delta)],.0067,fade(color,.753),leg,n=6)
                if no==9:
                    gem(g,(.179,s*.161,.354),(.009,.051,.05),'DFB458',spine,n=14,h=8)
                    arc(g,(.192,s*.161,.354),Y*.048,Z*.048,'A76439',.003,spine)
            if no==26:
                # Loose shoulder cape stays on the upper arm when bracing on one palm.
                y2=s*.214*w
                loft(g,[(.344,.127,.118,0,y2,fade(col,.715)),(.364,.142,.139,0,y2),(.411,.138,.139,0,y2),
                        (.471,.126,.112,0,y2),(.501,.069,.073,0,y2)],col,arm,20)
        if h['outfit'] in ('cloud','open'):
            # Directional fold strokes under the high collar.
            vals=[(.032,.153,.419),(.089,.136,.398),(.13,.093,.37),(.161,.029,.347)]
            line(g,[(x,y0*s,z) for x,y0,z in vals],[.0004,.0071,.0044,.00032],fade(col,1.56),spine,n=5)
            for j in range(3):
                x=.19+j*.014
                z=.069-.137*j
                line(g,[(.153,.067*s,z),(.156,.12*s,z-.052),(.159,.212*s,z-.101)],
                     [.0004,.0051,.0005],fade(col,1.4 if j%2 else .675),leg,n=5)
            # Sleeve lining just inside the flared cuff.
            radius=(.119 if s<0 else .142)*(1+(w-1)*.65)
            band(g,(0,y,-.038 if s<0 else -.079),radius,radius*.98,.011,'8F2431',fore,p=.85,n=18)
        if no in (4,8,16,17,27):
            yoke=[(.121,s*.119,.112),(.142,s*.061,.104),(.148,0,.098)]
            line(g,yoke,.0057,fade(col,.61),spine,n=5)
            for j in range(3):
                yy=s*.089*w+(j-1)*.039*w
                line(g,[(.185,yy-.016,.341),(.184,yy,.335),(.185,yy+.016,.341)],.0025,fade(col,.57),spine,n=4)
            if no!=8:
                line(g,[(.144,.135*s*w,.429),(.102,.161*s*w,.481),(.04,.153*s*w,.486),(-.109,.112*s*w,.463)],
                     .0067,fade(col,.61),spine,n=5)
        if no==3:
            garment=[(.117,.044*s,.222),(.107,.09*s,.216),(.093,.113*s,.209),(.054,.138*s,.184)]
            line(g,garment,[.0004,.006,.0037,.0004],fade(col,.65),spine,n=5)
            band(g,(0,y,-.14),.054,.051,.031,'281F2D',fore,n=16)
            band(g,(0,y,.003),.061,.059,.109,'B78C88',fore,n=16)
        if no==15:
            # Sewn pocket entry and an ivory strip under the jacket shoulder.
            edge=[(.148,s*.031,.167),(.127,s*.083,.144),(.079,s*.144,.132)]
            line(g,edge,.0083,fade(col,.63),spine,n=7)
            line(g,[V(p)+Z*.007 for p in edge],.0044,fade(col,1.18),spine,n=6)
            band(g,(0,y,-.093),.058,.053,.075,'B494BC',fore,n=14)
        if no in (12,14,30):
            c={12:'63343A',14:'433648',30:'292034'}[no]
            path=[(.016,.17*w*s,.091),(-.101,.188*s,.063),(-.183,.211*s,.04),
                  (-.228,.243*s,-.072),(-.314,.283*s,-.117),(-.407,.331*s,-.182)]
            if no==30 or s<0:ribbon(g,path,[(0,.015,.045),(0,.017,.031),(0,.027,.04),(0,.023,.039),
                    (0,.021,.036),(0,.012,.04)],c,[root,root,root,'Tailcoat','Tailcoat','Tailcoat'])
        if no==25:
            band(g,(0,y,.248),.123,.113,.008,'5B4242',arm,n=18)
            bone='Thigh'+k
            if s<0:
                paths=[(.09,-.176,.126),(.136,-.211,.055),(.11,-.254,-.066),(.082,-.279,-.198),(-.046,-.303,-.404),(-.172,-.373,-.533)]
                ribbon(g,paths,[(0,.019,.041),(.032,.038,.03),(.047,.031,.011),(.066,.022,.005),
                                (.064,.024,.004),(.048,.014,.006)],ac,[root,root,bone,bone,bone,bone])
            else:
                p=V((.159,.169,-.158))
                for j in range(3):arc(g,p+Y*(j-1)*.037+Z*.018*(j%2),Y*.021,Z*.016,'765D5B',.0029,bone,n=16)
        if no==29:
            band(g,(0,y,.018),.089,.082,.201,'9698A6',fore,p=.681)
            for j in (0,1):
                line(g,[(.091,y+s*.039,.129),(.092,y+s*.024,-.082)],.0043,'4A4E67',fore,n=5)
    if no in (3,10,14):
        # The short wrap garment overlaps at centre front rather than opening into a V.
        tone={3:'DB9FA5',10:col,14:col}[no]
        span=.282 if no!=14 else .221
        rows=[(.142,0,.053),(.157,.012,-.038),(.156,.02,-span*.52),(.157,.023,-span+.074)]
        ribbon(g,rows,[(.005,.114,.028),(.002,.11,.015),(.001,.091,.022),(.002,.06,.02)],tone,root)
        line(g,[(.151,-.11,.062),(.161,-.052,-.026),(.165,.049,-.079),(.166,.074,-span+.081)],
             .0039,fade(tone,.71),root,n=5)
    if no==25:
        for i in range(3):
            pts=[]
            for j in range(127):
                theta=j*pi/63
                roll=theta*21+i*2*pi/3
                pts.append(((.172+.011*cos(roll))*cos(theta),(.241+.011*cos(roll))*sin(theta),.029+.011*sin(roll)))
            line(g,pts,.014,'EEDDD1' if i%2 else 'DDD0C8',root,n=6)
