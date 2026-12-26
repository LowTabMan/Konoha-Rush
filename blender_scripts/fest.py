"""Course dressing based on the two supplied Konoha drawings."""
def posts(g,a,b,width,h=.66,n=1):
    for k in range(n+1):
        p=V((lerp(a,b,k/n),width,-.04))
        line(g,[p-Z*.33,p+Z*(h+.16)],.035,'8B5532',n=8)
        line(g,[p+Z*(h+.02),p+Z*(h+.069)],.045,'E1BF81',n=8)
    for k in range(n):
        start=lerp(a,b,k/n)
        end=lerp(a,b,(k+1)/n)
        steps=max(3,round((end-start)/.317))
        ps=[V((lerp(start,end,j/steps),width+.025*sin(j),h-.132*sin(pi*j/steps))) for j in range(steps+1)]
        line(g,ps,.012,'CF5036',n=5)
        for j in range(steps):
            c='F8DDA2' if j%2 else 'DC3524'
            l=ps[j].lerp(ps[j+1],.12)
            r=ps[j].lerp(ps[j+1],.88)
            mid=(r+l)*.5
            v=mid+V((.042,.051*sin(j*.81),-.235))
            polygon(g,[l,r,v],c)
def roadbits(col,pad):
    name,x0,x1,top,w=pad
    x0*=2
    x1*=2
    rng=random.Random(int(148*(1+x1)))
    g=newgeo()
    if name not in ('Palm','Catch'):
        # Earth rubbed into the moss. Height variation stays below a millimetre.
        m=int(6*(x1-x0))
        for j in range(m+1):
            t=j/m
            x=lerp(x0+.027,x1-.027,t)
            for k in range(6):
                f=k/5
                d=2*f-1
                y=d*(.306+rng.uniform(-.027,.023))+.022*sin(4*x)
                p=(x,y,.00045+.00006*j/m)
                colour0=fade(mix('DAA460','496A31',.71*abs(d)**4),rng.uniform(.76,1.14))
                q=point(g,p,colour0,None)
                if j and k:g['f'].append((q-7,q-1,q,q-6))
        if x1-x0>=4.:
            posts(g,x0+.47,x1-.48,w*.91,.62,max(1,int((x1-x0)/4.3)))
        # Painted arrow pairs following the rounded bark.
        for m in range(1+int((x1-x0)/9)):
            x=lerp(x0,x1,(m+.47)/(1+int((x1-x0)/9)))
            frac=(x-x0)/(x1-x0)
            r=max(.46,w*(1-.32*abs(frac*2-1)**5+.07*sin(8*frac)))
            d=V((x,-r-.06,-.224))
            polygon(g,[d+V((a,.0,b)) for a,b in ((-.36,-.141),(.35,-.141),(.41,.013),(.32,.147),(-.32,.147),(-.42,0))],'D9C08E')
            for j in range(3):
                p=d+X*(j-1)*.204-Y*.005
                for s in (-1,1):
                    polygon(g,[p+V((a,0,b*s)) for a,b in ((-.106,.124),(.009,.124),(.112,0),(0,0))],'AC3025')
    if name in ('Spring','Gate','Reed'):
        for j in range(15):
            y=(j-7)*w*.086
            d=V((x1-.16,y,-.211-.087*sin(4*j)))
            line(g,[d-X*.42,d,d+V((rng.uniform(.24,.57),.048*sin(j),rng.uniform(.02,.142)))],[.111,.087,.007],['4D3629','AB7443','EEC582'],n=6)
    return geo_object(col,'Trail_'+name,g,'Gates') if g['v'] else None
def braided_marker(col):
    g=newgeo()
    for z in (.718,1.82):
        for strand in range(2):
            ps=[]
            for j in range(221):
                a=j*pi/110
                twist=a*15+pi*strand
                r=.931+.029*cos(twist)
                y=max(.555,1.31+r*sin(a))-.026*cos(twist)
                ps.append(V((4+r*cos(a),y,z+.123*cos(a)+.03*sin(twist))))
            line(g,ps,.047,'E64328' if strand else 'FFE6AC',n=8)
    for j in range(11):
        t=j*2.39
        p=V((4,.598,1.16))
        arm=V((.096*cos(t),0,.087*sin(t)))
        line(g,[p+arm*.1,p+arm,p+arm*(2.44+.48*sin(j))],[.004,.015,.001],'CA9655',n=4)
    return geo_object(col,'Kick ropes',g,'Gates')
def smooth_course(s,n):
    c=s.collection.children['02  /  Line 1']
    base=lane_base(0)
    if 'Kick ropes' not in s.objects:
        tie=braided_marker(c)
        for k in range(1,n):
            cc=s.collection.children['02  /  Line '+str(k+1)]
            ob=newobj(cc,'L'+str(k+1)+'_Kick ropes',tie.data)
            ob.location=lane_base(k)
        for pad in PADS:
            obj=roadbits(c,pad)
            if obj:
                obj.parent=c.objects['Bough_'+pad[0]]
                for k in range(1,n):
                    cc=s.collection.children['02  /  Line '+str(k+1)]
                    prefix='L'+str(k+1)+'_'
                    ob=newobj(cc,prefix+obj.name,obj.data)
                    ob.parent=cc.objects[prefix+'Bough_'+pad[0]]
    for ob in c.objects:
        if 'takeoff' in ob or ob.data.get('curved'):continue
        for vert in ob.data.vertices:
            vert.co.y+=sideflow(vert.co.x)
        ob.data['curved']=True
        ob.data.update()
def bend_all(s,n,start,frames):
    for k in range(n):
        cc=s.collection.children['02  /  Line '+str(k+1)]
        prefix='' if not k else 'L'+str(k+1)+'_'
        movers=[cc.objects[prefix+'Bough_'+pad[0]] for pad in PADS]+[ob for ob in cc.objects if 'takeoff' in ob]
        track_pads(movers,k,start,frames)
