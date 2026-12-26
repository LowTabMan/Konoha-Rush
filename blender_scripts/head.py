"""Fitted, stylised faces. The local head origin is just above the eyes."""
def face_depth(y,z):
    # Interpolate each face ring to put brows and liners on the same curved surface.
    a=face_rings()
    for j in range(len(a)-1):
        if z<=a[j+1][0]:
            t=clamp((z-a[j][0])/(a[j+1][0]-a[j][0]))
            r=lerp(a[j][1],a[j+1][1],t)
            b=lerp(a[j][2],a[j+1][2],t)
            dx=lerp(a[j][3],a[j+1][3],t)
            return dx+r*max(.001,1-(abs(y)/b)**(2/.86))**.43
    return .08
def face_rings():
    return [(-.162,.032,.029,.065),(-.152,.058,.056,.052),(-.132,.084,.085,.037),(-.099,.113,.112,.019),(-.072,.132,.133,.008),(-.034,.142,.144,0),(.008,.144,.147,-.002),(.065,.142,.149,-.006),(.106,.13,.137,-.01),(.145,.097,.106,-.01),(.174,.045,.052,-.014)]
def facept(y,z,dx=.002):
    return V((face_depth(y,z)+dx,y,z))
def facial(g,h,root):
    a=h['palette']
    skin=a['skin']
    no=h['no']
    ink='21182B'
    kind=h['band']
    shade=mix(skin,'792239',.32)
    rows=[(z,r,d,x,0,fade(skin,.84+.16*smooth((z+.165)/.081))) for z,r,d,x in face_rings()]
    loft(g,rows,skin,'Head',32,.86)
    for s in (-1,1):
        gem(g,(-.012,s*.143,-.048),(.032,.024,.044),skin,'Head',14)
        gem(g,(-.009,s*.161,-.048),(.018,.007,.029),shade,'Head')
        if no in (5,16,18,19,23,25):
            for j in range(4 if no==18 else 1):
                gem(g,(-.004,s*.16,-.079+j*.016),(.008,.01,.008),'FFC853' if no in (5,25) else ink,'Head',8,5)
        # Eye whites, winged eyeliner, two-tone iris, pupil, catch lights.
        eye='Blink'+('.L' if s>0 else '.R')
        center=.064
        wide=.044 if h['build']!='heavy' else .042
        high=.0218 if h['build']=='agile' else (.0155 if h['build']=='heavy' else .0187)
        if no in (1,13,17):high=.022 if no==1 else (.029 if no==13 else .025)
        if no in (16,26,6,9,10,23,24,28,30):high=.0145
        if no==13:wide=.037
        up=[]
        down=[]
        for j in range(13):
            t=j/12
            y=s*(center+wide*(t*2-1))
            z=-.04+(.004 if no in (1,3,13,15,17,19) else .012)*t
            rise=sin(t*pi)**.56
            top=z+high*rise
            bottom=z-high*.83*rise
            up.append(facept(y,top,.005))
            down.append(facept(y,bottom,.004))
            if j:
                polygon(g,[up[-2],up[-1],down[-1],down[-2]],'FFF6E6',eye)
        if no in (11,12,19):
            line(g,up,.0084,'201A26' if no==12 else '79477B',eye,n=6)
        line(g,up+[facept(s*.119,-.018,.004)],[.001+.0035*sin(pi*t/15)+t*.00011 for t in range(13)]+[.0003],ink,eye,n=6)
        line(g,down,.006 if no==12 else [.0007+.0008*j/12 for j in range(13)],ink,eye,n=4)
        def iris(radius,col,delta,cy,cz):
            for j in range(16):
                p0=facept(cy*s,cz,delta)
                ring=[]
                for k in (j,j+1):
                    theta=2*pi*k/16
                    ring.append(facept((cy+radius*cos(theta))*s,cz+radius*1.058*sin(theta),delta))
                polygon(g,[p0]+ring,col,eye)
        iris(high*.899,ink,.0064,.059,-.034)
        iris(high*.792,a['iris'],.0072,.059,-.034)
        if no not in (14,15,18,11):
            rr=high*.692
            pts=[facept((.059+rr*cos(-pi*.195-i*.218))*s,-.034+rr*sin(-pi*.195-i*.218),.0077) for i in range(10)]
            line(g,pts,.0012,mix(a['iris'],'E6C7AB',.47),eye,n=5)
        if no in (3,10,15,19):
            for j in (0,1):
                line(g,[facept(s*(.087+j*.008),-.022-j*.005,.007),facept(s*(.107+.009*j),-.014+.003*j,.005)],[.0024,.0002],ink,eye,n=6)
        if no not in (14,15,11):
            iris(high*(.22 if no in (18,5,6,2,27) else .525),ink,.008,.059,-.033)
        elif no==11:
            line(g,[facept(.059*s,z,.009) for z in (-.05,-.032,-.017)],[.0002,.004,.0002],ink,eye,n=5)
        else:
            iris(.006,'EDE7FE',.0079,.059,-.033)
        if no in (5,6,27):
            for j in range(3):
                t=2*pi*j/3
                iris(.0025,ink,.0084,.059+.008*cos(t),-.033+.008*sin(t))
        if no==18:
            for j in range(2):
                r=.006+j*.004
                line(g,[facept(s*(.059+r*cos(k*pi/9)),-.033+r*sin(k*pi/9),.0085) for k in range(19)],.0007,ink,eye,n=4)
        iris(.004,'FFFFF0',.009,.055,-.025)
        iris(.0018,'FFFAE3',.009,.065,-.038)
        browShape=[(.017,-.008),(.049,.003),(.086,.015),(.11,.011)]
        if no in (3,8,10,14,15,19,21):
            browShape=[(.021,.002),(.053,.01),(.083,.012),(.108,.007)]
        if no in (5,6,9,16,24,26,29):
            browShape=[(.018,-.015),(.051,-.004),(.089,.008),(.119,.004)]
        if no in (13,17):browShape=[(.016,-.009),(.051,.007),(.082,.017),(.11,.01)]
        brow=[facept(s*y,z+.002,.005) for y,z in browShape]
        if no in (5,6,9,10,14,16,18,19,21,23,26,27,28,29):
            lid=[facept(y*s,z,.004) for y,z in ((.027,-.02),(.06,-.012),(.091,-.011),(.109,-.017))]
            line(g,lid,[.0004,.00155,.00094,.00024],shade,'Head',5)
        if no in (5,6,9,16,18,22,23,24,25,26,28,29,30):
            cheek=[facept(y*s,z,.0037) for y,z in ((.061,-.053),(.084,-.057),(.099,-.051))]
            line(g,cheek,[.0003,.00163,.00019],mix(ink,skin,.56),'Head',5)
        if no in (9,26,29):
            line(g,[facept(s*y,z,.0033) for y,z in ((.007,-.021),(.013,-.009),(.017,-.004))],[.0002,.00194,.00036],shade,'Head',6)
        if no!=12:line(g,brow,[.005,.014,.013,.003] if no in (13,17) else ([.005,.009,.009,.001] if no==26 else [.002,.006,.005,.0003]),mix(a['base'],ink,.48),'Head',n=6)
        if no in (1,22):
            for j in range(3):
                z=-.062-.018*j
                pts=[facept(s*(y-.009*j),z+dz*(1-j*.78),.0035) for y,dz in ((.062,.0),(.093,.005),(.121,.013))]
                if no==22:pts=[facept(s*(.079+j*.011+dy),z,.0035) for dy,z in ((.019,-.05),(0,-.077),(.014,-.092))]
                line(g,pts,[.0007,.0025,.0011],mix(ink,skin,.108),'Head',5)
        if no==5:
            line(g,[facept(s*y,z,.0035) for y,z in ((.027,-.04),(.036,-.062),(.066,-.086))],[.002,.0016,.00025],'86524A','Head',n=5)
        if no in (9,29):
            line(g,[facept(s*y,z,.0035) for y,z in ((.063,-.051),(.079,-.078),(.082,-.118))],[.007,.014,.006] if no==9 else [.0003,.007,.0008],'A62531','Head',n=6)
        if no==26 or no==25:
            # Tapered moustache and split goatee.
            line(g,[facept(s*y,z,.009) for y,z in ((.002,-.092),(.026,-.10),(.051,-.123),(.063,-.142))],[.009,.012,.008,.0003],a['tip'],'Head',n=7)
            line(g,[facept(s*y,z,.008) for y,z in ((.022,-.129),(.016,-.153),(.011,-.187))],[.011,.019,.0001],a['tip'],'Head',n=7)
        if no==6:
            line(g,[facept(s*y,z,.0034) for y,z in ((.033,-.074),(.044,-.066),(.054,-.074),(.066,-.069))],.00086,'A66D59','Head',5)
    # A short bridge, a tapered nose tip and a small cast shadow, clear in profile.
    nose=1.28 if no in (6,9,22,25,26,28,29,30) else 1.
    line(g,[facept(0,-.041,-.005),facept(0,-.061,.001*nose),facept(0,-.076,.012*nose),facept(0,-.085,-.003)],
         [.006,.008,.009,.007],skin,'Head',10)
    line(g,[facept(-.007,-.082,.008),facept(0,-.085,.009),facept(.006,-.08,.007)],[.0002,.0016,.0003],shade,'Head',5)
    mouth_ink=mix(ink,skin,.104)
    if no in (1,9,13,17,20,22,23,25):
        span={1:.051,9:.053,13:.042,17:.059,20:.047,22:.057,23:.041,25:.051}[no]
        def mouth(t,b):
            z=-.106+(.008 if no in (1,17,20,22,23) else .002)*t*t
            if no in (20,22,23):z+=.004*t
            return facept(t*span,z-b*(.021 if no in (13,17) else .0123)*(1-t**4),.006)
        for j in range(14):
            lo=(j-7)/7
            hi=(j-6)/7
            polygon(g,[mouth(lo,0),mouth(hi,0),mouth(hi,1),mouth(lo,1)],'FFF4DF' if no!=13 else '96323C','Head')
            if no==22:line(g,[mouth(lo,0),mouth((lo+hi)*.5,1),mouth(hi,0)],.00074,ink,'Head',4)
        for k in (0,1):line(g,[mouth(i/7,k) for i in range(-7,8)],.0014,ink,'Head',n=5)
        if no==13:
            line(g,[mouth(k/7,.18)+X*.002 for k in range(-6,7)],.0024,'FFF0E1','Head',n=5)
            line(g,[mouth(k/7,.76)+X*.002 for k in range(-5,6)],.003,'EF8B86','Head',n=5)
    else:
        gentle=no in (3,8,10,11,15,16,19,27)
        pts=[(-.034,-.107),(-.017,-.105),(.012,-.105),(.029,-.107)]
        if gentle:pts=[(-.034,-.103),(-.017,-.108),(.007,-.109),(.028,-.105),(.04,-.102 if no!=11 else -.098)]
        if no in (6,9,12,18,26,29):pts=[(-.043,-.114),(-.019,-.108),(.009,-.107),(.031,-.108),(.042,-.111)]
        tint=mix(skin,'A4203C',.57) if no in (10,19) else mouth_ink
        line(g,[facept(y,z,.0037) for y,z in pts],[.0004]+[.00194]*(len(pts)-2)+[.00037],tint,'Head',6)
        if no in (3,6,10,15,16,18,19,26,28,29):
            line(g,[facept(y,z,.0026) for y,z in ((-.014,-.117),(.001,-.118),(.014,-.116))],[.0002,.00148,.00034],mix(shade,skin,.12),'Head',n=4)
    # Continuous sculpted cap under the individual HairMesh locks.
    start=len(g['v'])
    n=36
    for j in range(9):
        t=j/8
        for i in range(n):
            angle=2*pi*i/n
            lower=(.067 if kind in ('none','gem','love','arm','ribbon') else .041)-.149*max(0,-cos(angle))-.03*sin(angle)**2
            if no in (13,17):lower=.016-.09*max(0,-cos(angle))
            if no==26:lower=.095-.052*sin(angle)**2-.18*max(0,-cos(angle))-.011*cos(14*angle)
            z=lerp(lower,.202,t)
            r=math.sqrt(max(.009,1-(z/.206)**2))
            x=-.009+.175*r*cos(angle)
            y=.17*r*sin(angle)
            point(g,(x,y,z),mix(a['base'],a['tip'],.18*t),'Head')
        if j:bridge(g,start+(j-1)*n,start+j*n,n)
    g['f'].append(tuple(start+8*n+j for j in range(n)))
    if no in (13,17):
        for j in range(19):
            f=(j-9)/10
            p=V((.159*math.sqrt(1-f*f),.157*f,.099-.034*abs(f)))
            gem(g,p,(.011,.009,.017),'E9DED6','Head',n=6,h=4,rot=Ry(.39))
    if kind in ('leaf','slash','tilted','steel','rain','oil','mist','stone','bandage','cloud','hood'):
        colour0='EEE2CF' if no==25 else ('97959B' if no in (9,29) else '202036')
        rot=Rx(-.385) if no==4 else (Rx(.16) if no==30 else Rx(0))
        c=V((0,0,.03 if no==4 else .06))
        if no==4:c.z=.003
        wrap=len(g['f'])
        loft(g,[(-.056,.158,.155,-.008),(-.046,.182,.172,-.008),(.044,.184,.174,-.008),(.054,.164,.16,-.008)],colour0,'Head',32,rot=rot,origin=c,cap=False)
        plate=len(g['f'])
        protector(g,c+X*.178,('mist' if no==30 else kind),'Head',1.06,rot)
        mark(g,'plateFaces',[plate,len(g['f'])])
        mark(g,'wrapFaces',[wrap,plate])
        if no in (9,29):
            for si in (-1,1):
                if no==29:
                    line(g,[(.117,.133*si,.077),(.095,.141*si,-.053),(.079,.107*si,-.12),(.101,.044*si,-.153)],[.024,.019,.018,.006],'AAA8AE','Head',n=7)
                else:
                    line(g,[(.139,.114*si,.077),(.165,.118*si,.123)],[.018,.002],'B5B5B6','Head',n=8)
        if no in (1,4,8,27,30):
            for si in (-1,1):
                silk='Silk'+('.L' if si>0 else '.R')
                ps=[(-.132,si*.086,.038),(-.212,si*.078,.033),(-.34,si*.102,.019+si*.038),(-.46,si*.123,-.012+si*.064),(-.59-.046*si,si*.167,-.067+si*.09)]
                wt=['Head',{'Head':.8,silk:.2},{'Head':.36,silk:.64},silk,silk]
                ribbon(g,ps,[(0,.009,.016),(0,.006,.021),(0,.002,.023),(0,.004,.019),(0,.005,.006)],colour0,wt)
    if kind=='ribbon':
        path=[V((-.033,.176*cos(t*pi/20),.034+.179*sin(t*pi/20))) for t in range(21)]
        line(g,path,.026,'962135','Head',10)
        plate=len(g['f'])
        protector(g,(.053,0,.194),'leaf','Head',.74,Ry(-1.06))
        mark(g,'plateFaces',[plate,len(g['f'])])
    if no in (4,24,30):
        col='17182D' if no==4 else ('292533' if no==24 else 'DCD2C6')
        loft(g,[(-.172,.092,.063,.029),(-.136,.128,.116,.017),(-.096,.152,.136,.01),(-.062,.15,.142,.006)],col,'Head',28,.81)
        if no==30:
            for j in range(5):line(g,[(.012+.154*cos(t*.09),.136*sin(t*.09),-.072-.019*j+.023*sin(t*.09)*(-1)**j) for t in range(-15,16)],.0037,'938582','Head',n=5)
    if no==24:
        loft(g,[(-.159,.088,.106,-.039),(-.084,.107,.166,-.066),(.035,.124,.181,-.053),(.109,.13,.166,-.04),(.197,.099,.085,-.009),(.211,.037,.046,-.009)],'35303B','Head',22)
    if no==7:
        # Revolved orange shell with converging grooves and a single visible Sharingan.
        plate=len(g['f'])
        gem(g,(.133,0,-.021),(.069,.152,.181),'E87920','Head',n=30,h=18)
        for k in range(11):
            guide=[]
            for j in range(24):
                t=j/23
                theta=2*k*pi/11+t*2.15
                y=-.052*(1-t)+.151*t*cos(theta)
                z=-.021-.012*(1-t)+.179*t*sin(theta)
                x=.135+.069*math.sqrt(max(.0,1-(y/.152)**2-((z+.021)/.181)**2))
                guide.append((x,y,z))
            line(g,guide,.0032,'7E361B','Head',n=5)
        gem(g,(.201,-.052,-.033),(.009,.029,.026),'170F19','Head')
        gem(g,(.21,-.052,-.033),(.003,.012,.012),'B32023','Head')
        gem(g,(.213,-.052,-.033),(.002,.005,.006),ink,'Head')
        mark(g,'plateFaces',[plate,len(g['f'])])
    if no==25:
        for si in (-1,1):
            gem(g,(.143,si*.065,-.033),(.022,.056,.03),'131119','Head',16,8,Rz(si*.32))
        line(g,[(.153,-.049,-.025),(.156,.049,-.025)],.006,ink,'Head')
    if no==10:
        polygon(g,[facept(y,z,.006) for y,z in ((-.014,.031),(0,.055),(.014,.031),(0,.011))],'63447F','Head')
    if no==12:
        for pts in [[(-3,4),(2,5)], [(-3,3),(-2,2)],[(0,3),(0,2)],[(3,4),(2,2)],[(-4,0),(-4,1),(4,1),(4,0)],[(-3,-1),(-2,0)],[(0,0),(0,-1),(2,-1)],[(3,0),(4,-1)],[(-1,-1),(-4,-4)],[(-1,-2),(3,-2),(0,-4),(-4,-5)],[(-2,-2),(1,-4),(4,-5)]]:
            line(g,[facept(.079+y*.006,.037+z*.006,.008) for y,z in pts],.0023,'7D1E2A','Head',n=5)
    if no in (18,19):
        for z in ([-.04,-.055,-.07,-.12] if no==18 else [-.119]):
            gem(g,facept(0,z,.011),(.005,.007,.005),ink,'Head',n=8,h=5)
    if no==19:
        for j in range(17):
            t=j*.93
            p=V((.08,-.159,.127))+Ry(t)@Z*(.017+.0023*j)
            gem(g,p,(.032,.024,.021),'E7E1F2' if j%2 else 'CECBE4','Head',n=7,h=5,rot=Ry(t+.848),power=.63)
    # Individually graded jaw and brow contours. All surface marks travel with the skin.
    jaw=.98 if no in (1,4,8,12,16,18,27,29) else .93
    if no in (9,17,22,25,26,30):jaw=1.112
    if no in (3,10,15,19):jaw=.937
    for i,p in enumerate(g['v']):
        v=V(p)
        k=smooth((-v.z-.054)/.094)
        v.y*=1+(jaw-1)*k
        if no in (9,11,16,18,22,23,24,25,26,28,29,30):v.z-=.007*k
        g['v'][i]=tuple(head_fit(v)+root)
def head_fit(v):
    return V((v.x*.888,v.y*.887,v.z*.882))
def comb(plate,no,v,guide,weight):
    # Work in the tilted forehead-guard frame. Overhanging locks clear the
    # enamel, short roots rise through the open top of the cloth wrap.
    if no==3:
        normal=Ry(-1.06)@X
        pt=V((.053,0,.194))
        depth=(v-pt).dot(normal)
        edge=abs((v-pt).dot(Ry(-1.06)@Z))
        inset=smooth((.142-abs(v.y))/.038)*smooth((.081-edge)/.031)
        if depth>-.022:v-=normal*((.022+depth)*.91*inset)
        return v,weight*.31
    if no==7:
        # Keep the orange mask completely in front of the hairline.
        side=smooth((v.x-.018)/.048)
        if v.z<.208:v.z+=(.208-v.z)*.85*side
        return v,weight*smooth((.087-v.x)/.11)
    if not plate:return v,weight
    z=.003 if no==4 else .06
    turn=Rx(-.385) if no==4 else (Rx(.16) if no==30 else Rx(0))
    p=turn.transposed()@(v-Z*z)
    r=math.sqrt((p.x+.008)**2+p.y*p.y)
    # A thin lock in front of the ear or one eye curves down outside the metal.
    fringe=guide.x>.041 and guide.z<-.031 and no in (5,8,9,14,20)
    if fringe:
        if guide.x>.151 and abs(guide.y)<.116:
            mover=smooth((.113-p.z)/.044)*smooth((p.z+.192)/.094)
            p.x+=max(0,.224-p.x)*mover*.97
        else:
            mover=smooth((.111-p.z)/.045)*smooth((p.z+.181)/.09)
            p.y+=max(0,.187-abs(p.y))*mover*.964*(1 if guide.y>0 else -1)
        weight=0.
    else:
        front=smooth((p.x-.092)/.061)*smooth((.166-abs(p.y))/.034)
        inside=.094
        outside=.213+.055*front
        # A smooth arch over the wrap has a nonzero thickness even at the last ring.
        region=smooth((r-inside)/.041)*smooth((outside+.057-r)/.057)
        if p.z<.105:
            depth=.105-p.z
            p.z+=region*depth*(1-.029/(depth+.043))
        weight*=smooth((r-.191-.054*front)/.093)
    return turn@p+Z*z,weight
def hairstyle(g,h,locks,root):
    a=h['palette']
    plate=h['band'] in ('leaf','slash','tilted','steel','rain','oil','mist','stone','bandage','cloud','hood')
    for verts,faces in locks:
        leader=verts[0]
        for record in verts:
            if record[4]>leader[4]:leader=record
        guide=V(leader[:3])*.0001
        n=len(g['v'])
        for x,y,z,t,w in verts:
            v=V((x,y,z))*.0001
            # Preserve the HairMesh rail topology. Comb the lowest locks clear of the
            # high collar and the raised offside shoulder in a one-palm pivot.
            no=h['no']
            if no in (2,3,5,7,8,9,10,11,12,15,18,19,20,21,22,23,24,25,27,28,29,30):
                back=smooth((.07-v.x)/.19)
                extent=1-smooth((-v.x-.16)/.27)
                tuck=(.52+.29*back)*extent
                if no in (8,2,15,25,29,27,30):tuck=min(.93,tuck+.11)
                if v.z<.032:v.z+=(.032-v.z)*tuck
                if v.x<-.198 and no in (15,28,9):v.z+=.059*smooth((-v.x-.198)/.198)
            base=mix(a['base'],a['tip'],clamp((t*.0001-.58)*1.41))
            if no==14 and v.x<.065 and v.z<-.023:v.z+=(.012-v.z)*.47*smooth((.065-v.x)/.09)
            # Keep the sidelight fringe on the front of the metal plate. Short locks
            # are guided forward so the back of the shoulder remains clear.
            if v.x>.076 and abs(v.y)>.068 and no in (2,3,5,8,10,11,14,15,19,20):
                reach=smooth((v.x-.076)/.038)*smooth((abs(v.y)-.068)/.046)*smooth((.075-v.z)/.065)
                v.z-=reach*({8:.019,10:.022,14:.024}.get(no,.074 if no in (2,3,11) else .052))
                v.x+=reach*.014
            if no in (1,8,18) and v.z>.092:
                v.z=.092+(v.z-.092)*(.934 if no!=8 else .99)
            if no==1 and v.z>.095:v.y*=1.078
            if no in (6,9) and v.x<-.19:
                v.y*=1+.12*smooth((-v.x-.19)/.34)
            if no in (3,19) and abs(v.y)>.124 and v.z<.017:
                v.z-=(.02-v.z)*(.655 if no==3 else .461)
            if no in (2,3) and v.x>.076 and v.z<-.018:
                reach=smooth((v.x-.076)/.049)*smooth((-.018-v.z)/.057)
                v.z+=reach*(.041 if no==2 else .022)
                v.x+=reach*(.058 if no==2 else .037)
            if no==19 and v.x>.062 and v.z<-.031:
                lift=smooth((-v.z-.031)/.059)*smooth((v.x-.062)/.042)
                v.z+=.059*lift
                v.x+=.028*lift
            if no==6 and v.x<-.268 and abs(v.y)>.224:
                v.z+=.06*smooth((-v.x-.268)/.139)*smooth((abs(v.y)-.224)/.091)
            if no==10 and v.x<-.198:
                v.z+=.072*smooth((-v.x-.198)/.163)
                v.y*=1+.097*smooth((-v.x-.198)/.13)
            if no in (5,8,9,10,14,15,20) and v.x>.12 and abs(v.y)>.083 and v.z<-.016:
                v.z+=min(.035,.38*(-.016-v.z))
            if no in (6,9,11,14,15,28,5,10) and guide.x<-.318:
                tlong=clamp(w*.0001)**.525
            else:
                tlong=clamp(w*.0001)
            v,t0=comb(plate,no,v,guide,tlong)
            wt={'Head':1-t0,'Slipstream':t0}
            point(g,head_fit(v)+root,base,wt)
        for f in faces:g['f'].append(tuple(i+n for i in f))
    mark(g,'tip',[i for i,ws in enumerate(g['w']) if ws['Slipstream']>.62])
