"""Long silhouettes visible at ground level, in free orbit and on the wide finish passes."""
def windsock(g,origin,direction,length,width):
    # A forked cloth tied to a post, with a bright turned upper edge.
    paths=[]
    for j in range(23):
        t=j/22
        p=origin+direction*t*length+Z*(width*(1.31*sin(9.4*t)+.64*sin(18*t)-.85*t))
        p+=direction.cross(Z)*width*1.22*sin(7.5*t)
        r=(1-.31*t)*width
        wing=Z*r+direction.cross(Z)*(.522*r*sin(13*t))
        if j==22:p-=direction*width*.85
        v=point(g,p-wing,'A62221',None)
        point(g,p,fade('D13A22',1+.158*cos(14*t)),None)
        point(g,p+wing,'F66133',None)
        if j:
            for k in (0,1):g['f'].append((v+k-3,v+k,v+k+1,v+k-2))
        paths.append(p+wing*.842)
    line(g,paths,.009,'FF8A49',n=4)
    for k,j in ((-1,0),(1,2)):
        point(g,p+k*wing+direction*.364,'D73D24',None)
        g['f'].append((v+1,v+j,len(g['v'])-1))

def cedar_belt(g,base,r):
    for band0 in (0,.5):
        points=[]
        for j in range(73):
            t=2*pi*j/72
            direction=X*cos(t)+Y*sin(t)
            p=base+direction*r*(1.06+.024*sin(7*t))+Z*(.18*sin(t*2)+r*.73*band0+t*.118)
            points.append(p)
        line(g,points,.115*r,'BC3227',n=6)
        line(g,[p+Z*(.07*r) for p in points],.032*r,'EA5932',n=5)
    windsock(g,points[-1],V((-.907,-.424,.134)),6.9,.18)

def loop_path(g,start,stop,side,bend,top,rng):
    # S-curves join outer cedar anchors and return below the six timed branches.
    course=stop-start
    n=72
    ps=[]
    for j in range(n+1):
        a=j/n
        p=start+course*a+Y*(side*bend*sin(2*pi*a)*sin(pi*a))+Z*(sin(pi*a)*(top+.96*sin(a*8)))
        ps.append(p)
    ring=[]
    for j,p in enumerate(ps):
        t=j/n
        axis=(ps[min(n,j+1)]-ps[max(j-1,0)]).cross(Z).normalized()
        radius=.746+.153*cos(t*17)+.52*(abs(t-.5)*2)**8
        edge=[(-1,-.15,'638238'),(-.798,-.024,'86A539'),(-.41,.006,'CF9C64'),(.41,.016,'D9B16D'),(.76,-.044,'92A735'),(1,-.163,'67903C'),(1,-.337,'466132'),(.85,-.511,'644129'),(.365,-.643,'674432'),(-.21,-.78,'48352B'),(-.721,-.613,'724C34'),(-.984,-.321,'463323')]
        for v,h,c in edge:
            point(g,p+axis*(v*radius)+Z*(h*radius),fade(c,rng.uniform(.85,1.08)),None)
        if j:bridge(g,len(g['v'])-2*len(edge),len(g['v'])-len(edge),len(edge))
        q=p+axis*(.873*radius)
        if j%6==0:
            line(g,[q-Z*.28,q+Z*.839],.046,'9A673A',n=7)
            line(g,[q+Z*.674,q+Z*.747],.05,'EBC065',n=6)
            if j%18==0:windsock(g,q+Z*.734,-axis,1.611,.147)
        if j and j%8==0:vine(g,q-Z*.16,rng.uniform(1,3.8),rng)
        a=V((0,0,.634-.177*sin(pi*(j%6)/6)))
        ring.append(q+a)
        for s in (-1,1):
            o=p+axis*(radius*.871*s)-Z*.064
            gem(g,o,(rng.uniform(.24,.42),.173,.117),rng.choice(['95AB32','5A8637','6F8C2C']),n=6,h=3)
            for k in range(3):leaf(g,o,V((rng.uniform(-.24,.24),.146*s,rng.uniform(.072,.234))),.053,'9FB43C',Z)
    line(g,ring,.014,'B26236',n=4)
    for j in range(1,len(ring)):
        a,b=ring[j-1],ring[j]
        polygon(g,[a.lerp(b,.134),a.lerp(b,.862),a.lerp(b,.5)-Z*.258+Y*.05],'D23A23' if j%2 else 'FFDFAC')

def outer_circuit(s):
    col=s.collection.children['01  /  The High Wood']
    if col.objects.get('The outer boughs'):return
    rng=random.Random(22261)
    g=newgeo()
    rings=[((-37.12,17.33,1.67),(-13.78,19.5,4.36),1,4.52,2.117),
        ((-13.78,19.5,4.36),(11.3,18.05,.47),1,4.236,-2.523),
        ((11.3,18.05,.47),(34.6,20.78,3.52),-1,3.73,-1.34),
        ((-30.06,-13.43,-4.32),(-5.3,-11.45,-1.82),-1,4.7,1.222),
        ((-5.3,-11.45,-1.82),(19.3,-17.05,-5.17),1,4.36,-2.394),
        ((19.3,-17.05,-5.17),(43.24,-12.76,-1.56),-1,6.32,1.96)]
    for p,q,side,bend,top in rings:loop_path(g,V(p),V(q),side,bend,top,rng)
    geo_object(col,'The outer boughs',g,'Moss')
    g=newgeo()
    # Long warm ribbons remain outside the playable envelope. The upper branches
    # frame the top of the course when looking back at the start from the finish.
    for index,(x,y,z) in enumerate([(-37.12,17.33,1.67),(-13.78,19.5,4.36),(11.3,18.05,.47),(34.6,20.78,3.52),(-30.06,-13.43,-4.32),(-5.3,-11.45,-1.82),(19.3,-17.05,-5.17),(43.24,-12.76,-1.56)]):
        pos=V((x,y,z))
        r=2.052+.47*cos(index*2.169)
        tints=['493227','583F32','704331','775131','97714A','554635']
        line(g,[pos+Z*h for h in (-29,-13,-2,3,14,30)],[r*1.64,r*1.226,r,r,r*.788,r*.522],tints,n=22)
        cedar_belt(g,pos+Z*1.698,r)
        for j in range(7):
            t=j*2.39
            arm=V((cos(t),sin(t),.133))
            point0=pos+Z*(6.85+rng.uniform(.31,8.9))
            end=point0+arm*rng.uniform(3.21,6.36)+Z*1.21
            line(g,[point0,point0.lerp(end,.39)+Z*.41,point0.lerp(end,.7)-Z*.211,end],[.733,.62,.43,.115],'645039',n=10)
            crown(g,end,rng.uniform(1.37,3.62),rng,True)
            crown(g,end+arm*1.341-Z*.487,1.472,rng,True)
        vine(g,pos-X*1.68,rng.uniform(3.36,8.47),rng)
    geo_object(col,'Sashes and cedars',g,'Canopy')
    g=newgeo()
    for i in range(440):
        x=rng.uniform(-36,45)
        y=rng.choice([rng.uniform(-6.9,-2.17),rng.uniform(14.55,19.43)])
        z=rng.uniform(-6,10.4)
        width=rng.uniform(.025,.069)
        p=V((x,y,z))
        d=Rz(x*2.81)@V((width*2.53,0.,.081*sin(i*1.52)))
        leaf(g,p,d,width,rng.choice(['F49F2E','DEB83C','FECE46','B7CE35']),Y)
    geo_object(col,'Amber in the air',g,'Spore')


def ease_sightlines(s):
    # The tracking lens travels inside a strand of the lower bank by the last overtake.
    # Rehang that bank toward the back and raise the foliage immediately above the leap.
    vines=s.objects['Lianas'].data
    grove=s.objects['Hanging gardens'].data
    if not vines.get('trim'):
        for p in vines.vertices:
            if p.co.y<0:p.co.y-=3.17
        vines['trim']=True
        vines.update()
    if not grove.get('trim'):
        for p in grove.vertices:
            x,y,z=p.co
            p.co.z+=3.18*smooth((-x-15.06)/6.7)*smooth((14.-y)/3.03)*smooth((z-2.37)/1.44)
        grove['trim']=True
        grove.update()
