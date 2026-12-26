"""Layered cedar woodland. The contact shelf is flat amid the undulating moss shoulders."""
def leaf(g,p,d,width,c,axis=Y):
    p=V(p)
    d=V(d)
    u=axis.cross(d).normalized()
    if u.length<.05:u=X.cross(d).normalized()
    mid=p+d*.45
    a=point(g,p,fade(c,.67),None)
    b=point(g,mid+u*width,c,None)
    k=point(g,mid+axis*width*.51,fade(c,1.08),None)
    e=point(g,p+d,fade(c,1.16),None)
    f=point(g,mid-u*width,fade(c,.85),None)
    g['f'].extend([(a,b,k),(a,k,f),(k,b,e),(f,k,e)])
def fern(g,p,length,rng):
    for j in range(5):
        d=Rz(j*2.39)@V((.92,0,.4))
        r=length*rng.uniform(.72,1.2)
        ps=[V(p)+r*(d*t+Z*(.53*t-1.11*t*t)) for t in (0,.25,.5,.75,1)]
        line(g,ps,[.008,.007,.006,.003,.001],'88AB3C',n=3)
        for t in (.15,.32,.49,.66,.83):
            for s in (-1,1):
                a=V(p)+r*(d*t+Z*(.53*t-1.11*t*t))
                leaf(g,a,r*(d*.19+s*d.cross(Z)*.155*(1.15-t)-Z*.08),r*.038,rng.choice(['ABC439','7CA835','529148','9ABB2D']),Z)
def vine(g,p,length,rng,r=.025):
    ps=[V(p)+V((.13*sin(j*.64),.16*sin(j*.45),-length*j/12)) for j in range(13)]
    line(g,ps,[r*(1.1-.06*j) for j in range(13)],'395439',n=5)
    for j in range(2,13):
        d=V(((-1)**j*.57,rng.uniform(-.6,.6),-.68))*rng.uniform(.13,.35)
        leaf(g,ps[j],d,d.length*.43,rng.choice(['6D9A32','7EB23B','376945','4F9545']))
def cedar(g,x,y,z0,z1,r,rng,hero=False):
    n=36 if hero else 13
    q=14 if hero else 6
    offsets=[rng.uniform(-1,1) for i in range(n)]
    start=len(g['v'])
    tint=rng.uniform(.85,1.13)
    for j in range(q+1):
        h=j/q
        z=lerp(z0,z1,h)
        for i in range(n):
            a=2*pi*i/n
            swell=1+.14*sin(i*7.31+.46*j)+.087*offsets[i]+.5*(1-h)**8
            radius=r*swell*(1.24-.48*h)
            if hero:radius=r*(1+.06*sin(i*6.67+j*.44)+.05*offsets[i])
            d=V((cos(a),sin(a),0))
            px=x+radius*d.x+(0 if hero else 1.24*sin(x+h*4))
            py=y+radius*d.y+(0 if hero else .84*cos(y+h*5))
            # A smooth planar relief at the front of the kick column.
            if hero:
                px=x+r*cos(a)*(1+.045*offsets[i])
                if sin(a)<-.79:py=.60
                else:py=max(.6,y+radius*d.y)
            moss=clamp(.24+.54*sin(3*a+z*.87)+.25*offsets[i])
            c=fade(mix('67483B','536439',moss),tint*(.81+.22*offsets[i]+.055*sin(j*.8+i)+.12*sin(a)))
            point(g,(px,py,z),c,None)
        if j:bridge(g,start+(j-1)*n,start+j*n,n)
    caps(g,start,start+q*n,n)
    if hero:
        for i in range(58):
            a=rng.uniform(0,2*pi)
            z=rng.uniform(-7,7)
            if sin(a)<-.58:continue
            base=V((x,y,z))
            ps=[base+V((r*cos(a+.03*sin(j)),r*sin(a+.03*sin(j)),j*.96)) for j in range(5)]
            line(g,ps,[.01,.028,.052,.044,.008],rng.choice(['513B36','916348','514A38','678140']),n=5)
        for i in range(11):
            a=2.65+rng.uniform(-.34,.66)
            p=(x+r*cos(a),y+r*sin(a),rng.uniform(-1,3.8))
            gem(g,p,(.23,.18,.07),'AC7854',n=9,h=4)
        vine(g,(x+.64,y-.12,4),2.65,rng,.034)
        vine(g,(x-.67,y+.12,2.52),3.7,rng,.024)
def bough(pad,rng):
    g=newgeo()
    name,x0,x1,z,width=pad
    x0*=2
    x1*=2
    length=x1-x0
    m=max(7,int(length*3.1))
    # Top strip spans at least 0.74 m across at every sole and palm location.
    rows=[(-.36,0),(.36,0),(.68,-.009),(.9,-.055),(1.,-.14),(1.,-.26),(.88,-.44),(.61,-.58),(.31,-.68),(0,-.7),(-.28,-.67),(-.61,-.56),(-.83,-.44),(-1,-.28),(-1,-.16),(-.92,-.081),(-.75,-.028)]
    n=len(rows)
    for j in range(m+1):
        t=j/m
        x=lerp(x0,x1,t)
        size=1-.32*abs(2*t-1)**5+.07*sin(8*t)
        for i,(y,v) in enumerate(rows):
            top=i in (0,1)
            px=x if top else x+rng.uniform(-.053,.053)
            py=y if top else y*max(.467,width*size)+.016*sin(.65*j)+rng.uniform(-.018,.018)
            pz=0 if top else v*size*(.76+width*.62)+rng.uniform(-.015,.009)
            if i in (0,1,2,3,4,14,15,16):
                c=fade(mix('537B36','A3B943',rng.random()),.91+.18*sin(x*1.5)-abs(v)*2)
            else:
                c=fade(mix('39232B','8F5A3E',.5+.3*sin(i*9.235+j*.11)),rng.uniform(.84,1.1))
            point(g,(px,py,pz),c,None)
        if j:
            # +X rings proceed clockwise in YZ, so bridge reversed.
            bridge(g,j*n,(j-1)*n,n)
    for j in (0,m):
        indices=[j*n+i for i in range(n)]
        g['f'].append(tuple(indices if j==0 else indices[::-1]))
    for side in (-1,1):
        for j in range(max(4,int(length*4.4))):
            t=rng.random()
            x=x0+t*length
            r=max(.46,width*(1-.32*abs(2*t-1)**5+.07*sin(8*t)))
            y=side*r*.93
            p=V((x,y,-.088))
            gem(g,p,(rng.uniform(.083,.26),.114,rng.uniform(.065,.125)),rng.choice(['557634','69922D','86A62E','527838']),n=7,h=4)
            for k in range(5):
                leaf(g,p+Z*.058,V((rng.uniform(-.12,.12),side*rng.uniform(.018,.19),rng.uniform(.035,.145))),.02,rng.choice(['7DA732','BCCF50','84A33B']))
            if j%11==0:vine(g,p,rng.uniform(.7,3.7),rng)
            if j%8==0:fern(g,p,rng.uniform(.2,.52),rng)
        for j in range(5):
            ps=[]
            for k in range(m+1):
                t=k/m
                size=1-.32*abs(2*t-1)**5+.07*sin(8*t)
                ps.append((lerp(x0,x1,t),side*max(.46,width*size)*(.99-j*.067+.07*sin(8*t+j)),size*(-.23-j*.071+.043*sin(15*t+j))))
            line(g,ps,.035+rng.random()*.019,rng.choice(['664438','47322C','865739','734935']),n=5)
    for j in range(int(length*6)):
        x=rng.uniform(x0,x1)
        p=V((x,rng.uniform(-.35,.35),.003))
        leaf(g,p,V((rng.uniform(-.1,.1),.056,0)),.023,rng.choice(['84A63A','E6B048','496739','76972C']),Z)
    return g
def crown(g,o,r,rng,detail):
    c=rng.choice(['426C37','366B49','2C5940','628735','779536','408647'])
    start=len(g['v'])
    n=9 if detail else 6
    gem(g,o,(r,r*.81,r*.47),c,n=n,h=5)
    for i in range(start,len(g['v'])):
        p=V(g['v'][i])-V(o)
        g['v'][i]=tuple(V(o)+p*rng.uniform(.84,1.13))
        g['c'][i*4:i*4+3]=fade(c,.88+p.z/r*.63)
    for i in range(38 if detail else 6):
        a=rng.random()*pi*2
        t=rng.uniform(-.55,.62)
        d=V((cos(a)*cos(t),.82*sin(a)*cos(t),.75*sin(t)))
        base=V(o)+d*r*.82
        leaf(g,base,d*r*rng.uniform(.24,.56),r*.105,fade(c,rng.uniform(.8,1.4)),Z)
def make_woods(col):
    rng=random.Random(73664)
    for side in (-1,1):
        for layer in range(3):
            g=newgeo()
            for j in range(18 if layer==0 else 24):
                x=-51+j*(6.25 if layer==0 else 4.87)+rng.uniform(-2.2,2.2)
                y=side*(11.7+layer*10+rng.uniform(0,7))+(13.6 if side==1 else 0)
                if layer==0 and side==1:y-=6.9
                r=rng.uniform(.88,2.45)
                cedar(g,x,y,-27,34,r,rng)
                for k in range(4):
                    z=rng.uniform(-10,16)
                    p=V((x,y,z))
                    a=rng.uniform(0,2*pi)
                    arm=V((cos(a),sin(a)*.67,.31))*rng.uniform(4.5,9.5)
                    ps=[p+t*arm+V((0,0,.83*sin(t*4.3))) for t in (0,.21,.53,.74,1)]
                    line(g,ps,[r*.57,r*.47,r*.3,r*.22,r*.07],['473334','654639','59473B','627038','678338'],n=8)
                    crown(g,ps[-1],rng.uniform(1.64,4.2),rng,layer==0)
                    if layer==0:
                        crown(g,ps[-2],rng.uniform(1.3,2.64),rng,True)
                        vine(g,ps[-2],rng.uniform(1.5,6.1),rng)
            geo_object(col,'Cedar • '+str(side)+' • '+str(layer),g,'Cedar')
    g=newgeo()
    for j in range(68):
        p=V((rng.uniform(-46,52),rng.uniform(-10,22),rng.uniform(-12,-7.2)))
        crown(g,p,rng.uniform(2,5.1),rng,True)
        if j%2==0:
            crown(g,(p.x,p.y,16+rng.random()*6),rng.uniform(2.6,6),rng,True)
    geo_object(col,'Cloud crowns',g,'Canopy')
    g=newgeo()
    for i in range(82):
        x=rng.uniform(-39,46)
        y=rng.choice([rng.uniform(-10,-5.7),rng.uniform(15.8,20)])
        z=rng.uniform(5.8,16.3) if y<0 else rng.uniform(2,16)
        vine(g,(x,y,z),rng.uniform(1.48,5.8),rng,rng.uniform(.02,.069))
    geo_object(col,'Lianas',g,'Canopy')
    g=newgeo()
    for i in range(1600):
        p=V((rng.uniform(-39,48),rng.uniform(-6,17),rng.uniform(-3.2,10.6)))
        r=rng.uniform(.004,.024)
        polygon(g,[p-X*r,p+Z*r*2,p+X*r,p-Z*r*2],rng.choice(['FFE599','FFFCED','FDDA57']))
    geo_object(col,'Fire pollen',g,'Spore')
def make_route(col):
    rng=random.Random(4492)
    obs=[]
    for pad in PADS:
        g=bough(pad,rng)
        o=geo_object(col,'Bough_'+pad[0],g,'Moss')
        o.location.z=pad[3]
        obs.append(o)
    for k in (-8,-6,0,4,6,7,10,12,18):
        g=newgeo()
        for j in range(24):
            p=V((rng.uniform(-.77,.44),rng.uniform(-.54,.56),rng.uniform(.03,.65)))
            leaf(g,p,V((rng.uniform(-.25,.04),.054,rng.uniform(-.12,.12))),rng.uniform(.021,.055),rng.choice(['BACC33','65932F','FBD943','56A441','F1A72D']))
        ob=geo_object(col,'Leaves_'+str(k),g,'Leaves')
        ob['takeoff']=k
        obs.append(ob)
    g=newgeo()
    cedar(g,4,1.31,-19,23,.84,rng,True)
    geo_object(col,'Kick_Cedar',g,'Cedar')
    g=newgeo()
    for x in (-28.65,35.9):
        for s in (-1,1):
            line(g,[(x,s*.89,-.58),(x,s*.89,3.33)],.051,'A33B2E',n=8)
            for z in (.36,2.39,3.24):
                line(g,[(x,s*.89,z),(x,s*.89,z+.05)],.064,'ECC26C',n=8)
            line(g,[(x+.08,s*.89,3.16),(x-1.1,s*.89,3.16)],.035,'422736',n=8)
            ps=[(x-.07-j*.21,s*.89+.061*sin(j*2),2.84) for j in range(6)]
            ribbon(g,ps,[(0,0,.28-.022*j) for j in range(6)],'DB3B28' if s==1 else 'FFE4A8')
            ribbon(g,[V(p)+Y*.005-Z*.167 for p in ps],(0,0,.018),'F4B643')
    geo_object(col,'Finish lanterns',g,'Gates')
    return obs
