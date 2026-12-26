"""Panelled jackets, mantles and lamellar protection, authored over the shared base."""
def mantle(g,h,tone,lining,z0,length,width,trim=None):
    sc,w=proportions(h)
    # Back and two side gores. A separately weighted free hem carries wind response.
    stitch='Tailcoat'
    no=h['no']
    for side in (-1,1):
        for part in range(2):
            ps=[]
            for j in range(10):
                t=j/9
                ring=[]
                for k in range(8):
                    f=(part+k/7)/2
                    theta=f*1.94
                    r=.15+.17*t+.022*sin(4*pi*f+3*t)*t
                    y=(.202*w+width*t)*sin(theta)*side
                    x=-r*cos(theta)-(.055+.35*length)*t*t-.058*t
                    z=z0-length*t+.053*t*t*sin(7*f+side)+.022*t*t*cos(14*f)
                    wt=smooth(t*1.48)
                    if no==9:wt=smooth(t)*.67
                    if z0<=.19:w0={'Pelvis':1-wt,'Tailcoat':wt}
                    else:w0={'Spine':1-wt,'Tailcoat':wt}
                    c=fade(tone,.87+.124*sin(6*pi*f+t))
                    if j==9:c=lining
                    if k==7 and part==1 and trim:c=trim
                    ring.append((point(g,(x,y,z),c,w0),V((x,y,z)),w0))
                ps.append(ring)
                if j:
                    for m in range(7):
                        a=ps[j-1][m][0]
                        b=ring[m][0]
                        face=(a,b,b+1,a+1)
                        g['f'].append(face if side<0 else face[::-1])
            if part==1:
                line(g,[r[-1][1] for r in ps],.0075,trim or lining,[r[-1][2] for r in ps],n=5)
            if no==8:
                # A line of curved, alternating red flame tongues running around the white cape.
                for m in range(7):
                    rows=[]
                    for depth in range(6):
                        t=depth/5
                        reach=.236 if (m+part)%3==0 else .144
                        v=t*reach*9
                        index=min(8,int(v))
                        a,b=ps[-1-index][m:m+2]
                        u,other=ps[-2-index][m:m+2]
                        left=a[1].lerp(u[1],v-index)
                        right=b[1].lerp(other[1],v-index)
                        tangent=right-left
                        mid=(left+right)*.5
                        theta=(m+.5+part*7)*1.94/14
                        out=V((-cos(theta),side*sin(theta),-.17))
                        rows.append(mid+out*.008+tangent*(.28*sin(t*5+m*.18)*t))
                    ribbon(g,rows,[tangent*r for r in (.599,.48,.316,.25,.123,.012)],lining,'Tailcoat')
def lamellae(g,h):
    no=h['no']
    col=h['palette']['cloth']
    sc,w=proportions(h)
    edge=mix(col,'120D19',.77)
    gold='AE8952' if no==6 else ('5A3238' if no==28 else '918D80')
    shadow=fade(col,.63)
    # Overlapping cuirass. Cords pass through eyelets rather than floating off the front.
    for j in range(4):
        z=.14+j*.077
        r=[.153,.143,.157,.168][j]
        d=[.185,.177,.196,.208][j]*w
        bone='Spine' if j else {'Pelvis':.38,'Spine':.62}
        band(g,(.003,0,z),r,d,.095,fade(col,.95+.046*j),bone,p=.59,n=20)
        band(g,(.003,0,z-.044),r+.004,d+.002,.011,edge,bone,p=.58,n=20)
        for side in (-1,1):
            c=V((r-.003,.09*w*side,z))
            line(g,[c+V((.001,0,-.049)),c+V((.009,0,-.038)),c+V((.01,0,-.005))],.006,gold,bone,n=7)
            for k in (-.049,-.003):gem(g,c+Z*k,(.005,.011,.009),edge,bone,n=7,h=4)
    for side in (-1,1):
        k='.L' if side>0 else '.R'
        bone='Arm'+k
        y=.214*w*side
        line(g,[(.142,side*.106,.373),(.102,side*.125,.458),(.015,side*.13,.487),(-.082,side*.126,.438),(-.149,side*.101,.373)],.033,shadow,'Spine',n=10)
        for j in range(3):
            p=V((0,y+side*(.041+j*.032),.462-j*.065))
            turn=Rx(.213*side)
            rad=.101+j*.012
            gem(g,p,(rad,.102,.069),fade(col,1.08-.076*j),bone,14,7,turn,.43)
            band(g,p+turn@Z*(-.048),rad+.001,.101,.012,edge,bone,turn,.55,14)
            for sig in (-1,1):
                c=p+Y*side*.099+X*sig*.051
                line(g,[c+Z*.019,c-Z*.017,c-Z*.038],.0066,gold,bone,n=6)
        # Thigh-local tassets keep the leg free when the knee folds under the torso.
        leg='Thigh'+k
        for j in range(4):
            z=-.043-.081*j
            rad=.101+j*.008
            for t in (0,1):
                tilt=Rz(side*(.085+1.317*t))
                p=V((0,.109*w*side,z))+tilt@X*(.119+j*.005)
                gem(g,p,(.023,rad,.062),col,leg,n=11,h=6,rot=tilt,power=.35)
                line(g,[p+tilt@V((.019,v,-.048)) for v in (-rad*.93,0,rad*.93)],.005,edge,leg,n=6)
                for sig in (-1,1):
                    q=p+tilt@V((.025,sig*rad*.64,0))
                    line(g,[q-Z*.036,q-Z*.061],.0048,gold,leg,n=5)
        if no in (28,29):
            band(g,(0,y,-.021),.073,.07,.224,col if no==28 else 'A6A7B3','Fore'+k,p=.72,n=12)
    mantle(g,h,'282238' if no==6 else shadow,shadow,.13,.571,.091)
def wardrobe(g,h):
    no=h['no']
    a=h['palette']
    col=a['cloth']
    ac=a['accent']
    under=a['under']
    shape=h['outfit']
    sc,w=proportions(h)
    root='Pelvis'
    body='Spine'
    black='272433'
    red='B02F2F'
    pearl='F9E4C8'
    chest=.14+(w-1)*.056
    cloud=shape in ('cloud','open')
    # Stand collar, cut back so the chin and sidelocks can turn outside.
    if no not in (2,10,14,15,23,25,26,30):
        r=.148 if cloud else (.101 if no==1 else .127)
        z=.556 if cloud else .519
        m=under if no in (1,6,8,16,28,29) else col
        loft(g,[(.435,.117,.141,-.006),(.473,r+.006,r+.018,-.012),(.497,r,r+.015,-.015),(z,r+.009,r+.023,-.01)],m,body,22)
        band(g,(-.01,0,z-.005),r+.011,r+.025,.014,red if cloud else fade(m,.7),body,n=24)
    if no in (1,3,4,8,13,15,16,17,27):
        zipline=[(.142,0,.026),(.138,0,.108),(.124,0,.165),(.127,0,.231),(chest+.018,0,.332),(chest+.019,0,.395),(.117,0,.449),(.108,0,.469),(.102,0,.505)]
        if no in (3,15):zipline=[(x+.032*math.exp(-((z-.338)/.082)**2),y,z) for x,y,z in zipline]
        if no!=13:
            line(g,zipline,.012,under if no==1 else fade(col,.54),body,n=7)
            line(g,[V(p)+X*.011 for p in zipline],.0039,'C9C4B8',body,n=6)
            gem(g,(.122,0,.469),(.009,.009,.021),'E1D2BB',body,n=8,h=6,power=.54)
    if no==1:
        # Uzumaki track jacket. The knitted yoke is separated cleanly at the chest.
        for side in (-1,1):
            # Inset piping where the dark yoke meets the orange front.
            points=[(.158,.008*side,.287),(.147,.072*side,.287),(.126,.118*side,.286),(.079,.163*side,.283),(.012,.182*side,.28)]
            line(g,points,.0042,'532D2A',body,n=5)
            line(g,[(.155,side*.039,.107),(.13,side*.099,.123),(.113,side*.123,.117)],[.0005,.0067,.001],fade(col,.75),body,n=6)
            line(g,[(.124,side*.068,.231),(.111,side*.109,.218),(.092,side*.144,.211)],[.001,.005,.0004],fade(col,.81),body,n=5)
        loft(g,[(.047,.149,.174,-.008),(.111,.145,.164,0),(.184,.126,.159,.002),(.267,.143,.182,.008),(.287,.149,.181,.009)],col,body,24,.83)
        band(g,(-.006,0,.032),.147,.18,.061,under,root)
        line(g,[(.143,0,.029),(.154,0,.108),(.138,0,.19),(.157,0,.286),(.149,0,.325)],.018,under,body,n=10)
        line(g,[(.162,0,.029),(.173,0,.108),(.157,0,.19),(.174,0,.286),(.166,0,.325)],.0037,'D5D1C9',body,n=6)
        for j in range(23):
            t=2*pi*j/23
            line(g,[(.104*cos(t)-.012,.122*sin(t),.471),(.111*cos(t)-.01,.126*sin(t),.518)],.0032,'514A55',body,n=5)
        for side in (-1,1):
            line(g,[(.127,side*.063,.095),(.115,side*.098,.153),(.097,side*.115,.183)],.0046,'AC4522',body,n=6)
        d=V((-.14,0,.365))
        disc(g,d,Y*.083,Z*.083,'BA3029',body)
        line(g,[d-X*.004+(Y*cos(j*.31)+Z*sin(j*.31))*(.00205*j) for j in range(38)],.006,'5D2730',body,n=6)
        band(g,(0,.214,.377),.098,.091,.11,'3E3941','Arm.L',p=.69)
        for j in range(4):
            gem(g,((j-1.5)*.032,.304,.38),(.013,.009,.048),'A8A4AA','Arm.L',n=8,h=5,power=.5)
    if shape=='lamellar':lamellae(g,h)
    if no==26 or no in (8,9,10):
        tone={26:col,8:'F3E2CC',10:'415B40',9:'9D3232'}[no]
        inner={26:'A9A1AD',8:'B53430',10:'293E30',9:'651E29'}[no]
        mantle(g,h,tone,inner,.467,.985 if no in (8,26) else .819,.186,inner if no==9 else tone)
        for side in (-1,1):
            # Two lapels crossing the shoulder. The Raikage's chest is exposed between them.
            p=[(-.161,side*.126*w,.351),(-.092,side*.168*w,.49),(.008,side*.174*w,.517),(.098,side*.148*w,.451),(.135,side*.122*w,.34),(.122,side*.124*w,.202),(.119,side*.154*w,.07)]
            if no==26:p=[(x+.055 if 0<x and .3<z<.48 else x,y,z) for x,y,z in p]
            ribbon(g,p,[(.003,side*.054,.008)]*len(p),tone,body)
            line(g,p,.023,tone,body,n=7)
            if no in (26,8):
                # Folded shoulders and standing neck guard.
                gem(g,(-.046,side*.211*w,.46),(.136,.134,.074),tone,body,n=14,h=7,rot=Rx(-side*.28),power=.72)
                line(g,[(-.125,side*.081,.47),(-.118,side*.113,.541 if no==26 else .519),(-.02,side*.161,.565 if no==26 else .523),(.068,side*.154,.519),(.11,side*.138,.431)],.032,tone,body,n=8)
            if no==26:
                for j in range(2):gem(g,(.177,side*.164,.371+j*.053),(.011,.013,.022),'DEB870',body,n=7,h=4,power=.41)
            if no==9:gem(g,(.158,side*.141,.371),(.013,.048,.048),'D9AC56',body,n=12,h=6)
    if no==26:
        for side in (-1,1):
            # Brocade lining and five gold clasps down the outer lapel.
            profile=[(.132,side*.168,.489),(.173,side*.185,.469),(.19,side*.181,.394),(.187,side*.178,.354),(.154,side*.171,.303),(.138,side*.172,.232),(.113,side*.186,.11),(.09,side*.196,.026)]
            ribbon(g,profile,(0,.051,.003),col,body)
            for k in (1,2,3,4,5):
                p=V(profile[k])+X*.005+Y*side*.029
                gem(g,p,(.006,.011,.016),'C69141',body,n=6,h=4,power=.54)
            line(g,[V(p)+Y*side*.045 for p in profile],.005,'AC8F63',body,n=6)
        band(g,(0,0,.071),.166,.216,.135,'3F3642',root,p=.71,n=22)
        for j in (-1,1):band(g,(0,0,.071+j*.061),.169,.22,.012,'BE8E45',root,p=.71,n=22)
        for side in (-1,1):
            for j in range(3):
                line(g,[(.164,side*.061,j*.031+.034),(.145,side*.137,j*.031+.055),(.091,side*.194,j*.031+.043)],.007,ac,root,n=6)

    # Specialised fronts and hems. Profile id follows the printed plate, not lane order.
    if cloud:
        mantle(g,h,col,'7A1F2C',.432,1.121,.194,ac)
        for side in (-1,1):
            limb='Thigh.L' if side>0 else 'Thigh.R'
            # Side panels split at the hip so that the knees and contact foot remain readable.
            for j in (0,1):
                q=V((0,side*.091*w,0))
                ring=[]
                for f in range(8):
                    t=f/7
                    p=q+V((.129+.034*t,side*(.014+.043*t),.057-.588*t+.014*sin(t*5+side)))
                    a=p+Y*side*(.119+.071*t)
                    b=p-Y*side*(.101+.012*t)
                    if j:
                        a=q+V((-.149-.11*t,side*(.119+.103*t),.057-.588*t+.014*sin(t*5+side)))
                        b=p+Y*side*(.119+.071*t)
                    u=point(g,a,fade(col,.94+.061*sin(t*9)),limb)
                    v=point(g,b,fade(col,.73+.132*cos(t*8)),limb)
                    ring.append((a,b))
                    if f:
                        face=(u-2,u,v,v-2)
                        g['f'].append(face if side<0 else face[::-1])
                line(g,[r[1] for r in ring],.006,ac if side==-1 and not j else '211A28',limb,n=5)
                line(g,[ring[-1][0],ring[-1][1]],.008,'7C202D',limb,n=6)
            # Raised pleat and a vermilion inner edge on the front split.
            for j in range(2):
                ridge=[]
                for k in range(8):
                    t=k/7
                    y=(.091*w-.075+.077*j+.064*t)*side
                    ridge.append((.129+.034*t+.004*sin(pi*t),y,.057-.588*t+.014*sin(t*5+side)))
                line(g,ridge,[.001,.003,.006,.009,.009,.007,.004,.001],fade(col,.76+.42*j),limb,n=6)
            cloud_mark(g,(.004,(.091*w+.193)*side,-.219),X,Z,Y*side,.078,ac,limb)
            if side<0:cloud_mark(g,(.161,-.142*w,-.336),Y,Z,X,.087,ac,limb)
            if side>0:cloud_mark(g,(.166,.164*w,-.443),Y,Z,X,.078,ac,limb)
            if no==23:
                line(g,[(.12,.121*w*side,.456),(.159,.066*side,.319),(.152,.028*side,.183)],.034,col,body,n=8)
                line(g,[(.132,.101*w*side,.46),(.171,.052*side,.315),(.161,.012*side,.167)],.008,ac,body,n=5)
        if no!=23:
            path=[(.151,.003,.049),(.138,.003,.135),(.125,.003,.206),(.156,.003,.337),(.145,.003,.396),(.151,.003,.46),(.151,.003,.546)]
            line(g,path,.009,ac,body,n=6)
        cloud_mark(g,(.175,-.018,.194 if no==23 else .278),Y,Z,X,.11,ac,body)
        cloud_mark(g,(-.196,0,.337),-Y,Z,-X,.082,ac,body)
        for side in (-1,1):
            y=.214*w*side
            cloud_mark(g,(0,y+side*.116,.321),X,Z,side*Y,.062,ac,'Arm.L' if side>0 else 'Arm.R')
    if shape in ('vest','hokage'):
        for side in (-1,1):
            # Two stitched banks of three scroll pockets and a quilted yoke.
            d=V((.138,side*w*.089,.303))
            gem(g,d,(.029,.065*w,.092),fade(col,.84),body,n=12,h=7,power=.42)
            for i in range(3):
                center=d+V((.024,(i-1)*.039*w,0))
                gem(g,center,(.016,.019*w,.076),fade(col,1.046),body,n=10,h=6,power=.41)
                gem(g,center+X*.012+Z*.047,(.01,.021*w,.029),fade(col,.948),body,n=9,h=5,power=.43)
                gem(g,center+V((.023,0,.036)),(.004,.006,.006),'D9CCAD',body,n=7,h=4)
            gem(g,(.043,side*.157*w,.464),(.126,.066,.049),col,body,n=12,h=7,rot=Rx(-side*.174),power=.56)
            gem(g,(.164,side*.137*w,.457),(.007,.012,.013),'D0CBBE',body,n=8,h=6)
        for j in range(2):band(g,(0,0,.113+.062*j),.144,.17*w,.055,fade(col,.84+.1*j),body,p=.73)
        if no!=8:
            for side,bone in ((1,'Arm.L'),(-1,'Arm.R')):
                centre=V((0,side*(.214*w+.089*(1+(w-1)*.65)),.33))
                if no==27:
                    disc(g,centre,X*.054,Z*.054,'A93036',bone)
                    polygon(g,[centre+q+Y*.002*side for q in (-X*.051+Z*.003,X*.051+Z*.003,X*.011-Z*.048,-X*.012-Z*.048)],'F4E5CE',bone)
                    line(g,[centre-Z*.022,centre-Z*.071],.008,'F4E5CE',bone,n=6)
                elif no==16:
                    band(g,(0,side*.214*w,.348),.104,.097,.097,'1F2134',bone)
                    protector(g,centre+Y*side*.011,'arm',bone,.67,Rz(side*pi*.5))
                elif no==4:
                    disc(g,centre,X*.055,Z*.055,'B04044',bone)
                    line(g,[centre+Y*side*.007+(X*cos(t*.416)+Z*sin(t*.416))*t*.00154 for t in range(28)],.005,'682634',bone,n=5)
    if no in (2,11):
        mantle(g,h,'37334E' if no==2 else col,'413247' if no==2 else 'AC8D6F',.124,.644 if no==11 else .538,.163)
        # Braided obi: helical plies wound around an elliptical waist.
        for j in range(2 if no==2 else 1):
            for strand in range(3):
                path=[]
                for step in range(137):
                    phi=step*pi/68
                    turn=phi*24+2*pi*strand/3
                    r=.019*cos(turn)
                    path.append(((.163+r)*cos(phi),(.196*w+r)*sin(phi),.069+j*.061+.018*sin(turn)))
                line(g,path,.026,fade(ac,.9+.14*strand),root,n=6)
        if no in (2,11):
            for side in (-1,1):
                limb='Thigh.L' if side>0 else 'Thigh.R'
                for j in range(2):
                    edge=[]
                    for i in range(10):
                        t=i/9
                        cx=.086+.056*t
                        cy=(.14+.034*t)*w*side
                        z=.086-(.515 if no==2 else .633)*t+.041*t*sin(5*t+side)
                        pts=[(cx+.034,cy+side*(-.106+.103*t),z+.025*t),(cx+.037,cy+side*(.033+.056*t),z-.046*t),(-.084-.154*t,cy+.103*side,z+.01*t)]
                        a,b=pts[j:j+2]
                        u=point(g,a,fade('38344B' if no==2 else col,.71+.165*j),limb)
                        b0=point(g,b,fade('38344B' if no==2 else col,.97-.201*j),limb)
                        if i:g['f'].append((u-2,u,b0,b0-2))
                        edge.append(a)
                    line(g,edge,.003,'1B1728' if no==2 else 'A28A6D',limb,n=5)
        if no==2:
            for side in (-1,1):
                for strand in range(3):
                    path=[]
                    for j in range(36):
                        t=j/35
                        a=pi*t*9+2*pi*strand/3
                        path.append((.183+.01*t+.019*cos(a),side*(.018+.046*t)+.019*sin(a),.12-.288*t))
                    line(g,path,.018,fade(ac,.86+.13*strand),root,n=5)
                c=V((.192,.071*side,-.165))
                line(g,[c,c-Z*.027,c-Z*.085],[.022,.025,.039],ac,root,n=9)
                p=[(.105,.142*side,.431),(.048,.144*side,.497),(-.019,.141*side,.531),(-.099,.123*side,.503)]
                line(g,p,.04,col,body,n=8)
            opening=[(-.089,.458),(-.049,.366),(0,.254),(.046,.366),(.089,.458)]
            polygon(g,[(.158,y,z) for y,z in opening],h['palette']['skin'],body)
            line(g,[(.164,y,z) for y,z in opening],.008,fade(col,.744),body,n=6)
        else:
            for side in (-1,1):
                arc(g,(-.164,side*.208,.184),Y*.109,Z*.151,ac,.042,root)
                line(g,[(.033,side*.13,.451),(.134,side*.079,.389),(.136,side*.031,.222)],.014,fade(col,.79),body)
    if no in (3,10,14,12,30,25):
        if no==3:tone='DE9FA7'
        elif no==25:tone=col
        elif no==30:tone='383043'
        else:tone=col
        mantle(g,h,tone,fade(tone,.69),.096,.63 if no==12 else .357,.127)
        for side in (-1,1):
            label='Thigh.L' if side>0 else 'Thigh.R'
            x=.124
            y=side*.095*w
            end=-.428 if no==12 else (-.133 if no in (14,30) else -.255)
            ps=[(x+.027*t,y+side*.033*t,.054+(end-.054)*t) for t in (0,.29,.64,1)]
            sizes=[(.005,.103+.032*t,side*.043) for t in (0,.29,.64,1)]
            ribbon(g,ps,sizes,tone,label)
            line(g,[V(p)+V(r)*side for p,r in zip(ps,sizes)],.006,fade(tone,.73),label,n=5)
            if no==3 and side==1:
                gem(g,(.154,.128,-.099),(.016,.052,.059),'DB9CA4',label,n=9,h=6,power=.44)
                gem(g,(.169,.128,-.061),(.011,.059,.022),'F2BABA',label,n=8,h=4,power=.52)
        if no in (10,14,25,30):
            c={10:'29243A',14:'332C39',25:'8D1C2A',30:'30303F'}[no]
            for j in range(4):band(g,(0,0,.063+j*.036),.153,.184*w,.048,fade(c,.871+.08*(j%3)),root,Ry(.07*(-1)**j),p=.79,n=20)
        if no in (10,14):
            for side in (-1,1):
                path=[(.036,side*.162,.449),(.153,side*.089,.391),(.164,.019*side,.316),(.128,-.068*side,.207)]
                line(g,path,.025,fade(col,.834),body,n=7)
            if no==10:polygon(g,[(.181,-.078,.429),(.185,0,.346),(.181,.078,.429)],h['palette']['skin'],body)
    if no==15:
        for side in (-1,1):
            line(g,[(-.133,side*.064,.357),(-.117,side*.124,.427),(.009,side*.164,.472),(.114,side*.133,.428),(.162,side*.049,.39)],[.072,.061,.05,.046,.013],'F2DFCA',body,n=10)
        protector(g,(.141,0,.469),'neck',body,.718)
    if no in (13,17):
        band(g,(0,0,.088),.152,.184*w,.092,red,root,p=.65)
        protector(g,(.159,0,.089),'waist',root,.847)
        for side in (-1,1):
            wt=[root,root,{'Tailcoat':.5,'Pelvis':.5},'Tailcoat','Tailcoat']
            ribbon(g,[(-.041,-.161*w,.091),(-.132,-.229,.101),(-.263,-.246,.073*side),(-.428,-.266,.061*side),(-.561,-.273,.143*side)],(0,.01,.031),red,wt)
    if no==12:
        for j in range(3):band(g,(0,0,.088+j*.059),.156,.184*w,.063,'65616B' if j%2 else '736D73',root,p=.64)
    if no==25:
        sash=[(.097,.205,.486),(.195,.146,.418),(.206,.07,.337),(.193,-.014,.263),(.165,-.149,.163)]
        ribbon(g,sash,[(0,.048,-.043),(0,.061,-.053),(0,.076,-.054),(0,.111,-.068),(0,.072,-.084)],'EEE5E2',body)
        for sig in (-1,1):
            line(g,[V(p)+V((.003,.061,-.048))*sig for p in sash],.005,'6B5653',body,n=5)
        for j in range(3):line(g,[(.21,.13-j*.024,.352),(.203,.103-j*.024,.307)],.0037,ac,body,n=5)
        gem(g,(.192,.153,.421),(.016,.047,.034),'D2C7BD',body,8,6,Rx(-.57),.48)
        gem(g,(.211,.154,.426),(.005,.009,.009),'68504F',body,n=6,h=4)
        for j in range(2):band(g,(0,0,.493+.042*j),.16,.183,.068,'EDE6E5',body)
        for side in (-1,1):
            bone='Arm.L' if side>0 else 'Arm.R'
            band(g,(0,.268*side,.309),.121,.114,.105,ivory_tone(),bone,p=.74)
            band(g,(0,.268*side,-.018),.092,.091,.151,ivory_tone(),'Fore.L' if side>0 else 'Fore.R',p=.69)
            for j in (-1,1):
                gem(g,(.078,.268*side+j*.039,-.018),(.009,.014,.061),ac,'Fore.L' if side>0 else 'Fore.R',n=8,h=5,power=.43)
            ps=[(-.111,.118*side,.519),(-.24,.146*side,.462),(-.493,.19*side,.391),(-.734,.23*side,.308),(-.882,.262*side,.229)]
            ribbon(g,ps,(0,.017,.066),'ECE6E0',[body,body,'Tailcoat','Tailcoat','Tailcoat'])
    if no==30:
        for side in (-1,1):
            bone='Fore.L' if side>0 else 'Fore.R'
            f=.214*w*side
            band(g,(0,f,-.004),.089,.082,.198,'D5CFC7',bone)
            for j in range(17):
                theta=2.39*j
                gem(g,(.088*cos(theta),f+.08*sin(theta),-.081+.016*(j%11)),(.021,.017,.025),'302838',bone,n=7,h=4)
            leg='Thigh.L' if side>0 else 'Thigh.R'
            for j in range(8):
                t=pi*j/4
                line(g,[(.12*cos(t),side*.098*w+.107*sin(t),-.062),(.119*cos(t),side*.098*w+.11*sin(t),-.236),(.088*cos(t),side*.098*w+.089*sin(t),-.421)],.003,'4F4856',leg,n=4)
def ivory_tone():return 'EFE8DE'
def cloud_mark(g,p,u,v,d,r,ac,bone):
    # Five connected scallops and a long tapered wisp in a raised white border.
    p=V(p)
    u=V(u)*r
    v=V(v)*r
    for extra,c,z in ((.079,'F6E6D7',.0),(.0,ac,.0027)):
        q=p+d*z
        for x,y,a in ((-.438,-.061,.446),(-.057,.392,.497),(.441,.322,.389),(.66,-.109,.351),(.103,-.187,.47)):
            disc(g,q+x*u+y*v,u*(a+extra),v*(a+extra),c,bone,15)
            q=q+d*.00017
        polygon(g,[q+u*x+v*y for x,y in ((-.53,.248+extra),(-1.32-extra,-.19),(-.718,-.162-extra),(-.422,-.381))],c,bone)

    # Enamel curls follow the perimeter into the red fill.
    for cx,cy,r0,a0,d0 in [(.427,.297,.368,2.025,-3.69),(.671,-.118,.32,1.076,-3.224),(-.462,-.066,.373,1.812,-2.671)]:
        path=[]
        for i in range(14):
            t=i/13
            ang=a0+d0*t
            rad=r0*(1.-.44*t*t)
            path.append(p+d*.005+u*(cx+rad*cos(ang))+v*(cy+rad*sin(ang)))
        line(g,path,[r*.037*(1.-(i/13)**3)+.0001 for i in range(14)],'FFF2DB',bone,n=5)
