"""Hand-bound terrace foundations, entrance streamers and the trunk impact beats."""
def finishline(s):
    col=s.collection.children['01  /  The High Wood']
    if col.objects.get('Terrace roots'):return
    rng=random.Random(9206)
    g=newgeo()
    # Finish posts are carried down to the outer wood, with rope-wrapped knees.
    for sign0 in (-1,1):
        p=V((36,6.95+sign0*8.02,0))
        line(g,[p+Y*1.317*sign0-Z*19.06,p+Y*.076*sign0-Z*4.221,p-Z*.446,p+Z*.096],
              [.846,.49,.334,.295],['503834','725236','925636','BC6D38'],n=12)
        for k in range(5):band(g,p-Z*(.044+k*.073),.349,.351,.062,rng.choice(['CA9A60','D48C42','D1AB6A']),None,n=12)
        line(g,[p-Y*1.573*sign0-Z*.588,p-Z*.643,p+Y*1.78*sign0-Z*.904],[.144,.226,.166],'673A29',n=9)
        for side in (-1,1):
            line(g,[p-Z*1.94,p+X*(2.61*side)-Z*.607],[.172,.108],'814A31',n=8)
        x0=35.55
        for row in range(5):
            q=V((32.36+1.85*row,sign0*6.278+(11.78 if sign0>0 else 0),-.4 if sign0<0 else 3.2))
            line(g,[q-Z*23,q-Z*6.821,q-Z*2.85,q],[.961,.447,.328,.295],'523529',n=9)
            line(g,[q-Z*3.1,q-X*1.636+Z*.4],.17,'6B4933',n=7)
            if row%2==0:
                q.z-=1.681
                for d in (-1,1):
                    q2=q+V((d*2.681,sign0*2.213,1.016))
                    line(g,[q,q.lerp(q2,.46)-Z*.63,q2],[.677,.389,.15],'604029',n=8)
                    crown(g,q2,1.951,rng,True)
                    vine(g,q2-X*.24,rng.uniform(1.71,3.43),rng)
    for k in range(6):
        x=-31.13
        p=V((x,k*2.78,k*1.02))
        for d in (-1,1):
            q=p+Y*d*1.191-X*.531
            line(g,[q-X*.832-Z*.029,q-X*.829+Z*1.063],.063,'996139',n=8)
            for h in (.48,.843):line(g,[q-X*.832+Z*h,q+X*1.248+Z*h],.052,'BA8355',n=8)
        for x in (-31.11,40.65):
            o=V((x+.96,k*2.78,k*1.02-11.56))
            line(g,[o-Z*15,o-Z*4.9,o+Z*.2],[1.212,1.11,.769],'3D352B',n=8)
    geo_object(col,'Terrace roots',g,'Gates')
    g=newgeo()
    for i in range(8):
        x=-37.889-rng.uniform(.09,3.29)
        y=i*3.78-7.253
        p=V((x,y,rng.uniform(-2.28,1.19)))
        line(g,[p-Z*26,p-Z*4.78,p+Z*.21,p+Z*7.31],[1.536,.935,.73,.592],'5C4630',n=8)
        for j in range(6):
            v=V((rng.uniform(-1.715,1.611),rng.uniform(-2.362,2.748),rng.uniform(.931,6.348)))
            q=p+v
            line(g,[p+Z*(v.z*.61),q-v*.42-Z*.309,q],[.498,.266,.131],'63412C',n=8)
            crown(g,q,rng.uniform(1.174,2.369),rng,True)
            if j%2==0:vine(g,q,rng.uniform(1.48,4.35),rng)
        if i%2==0:
            anchor=p+Z*3.78+X*.516
            windsock(g,anchor,Y,4.383,.146)
    geo_object(col,'Dawn canopy',g,'Canopy')

def impact(s,n,start,frames):
    # A kick lifts wood flakes and a short sunlit spray, each with a separate
    # acceleration curve. Stagger the accents for every lane's actual touchdown.
    for kind in (0,1):
        label='Footfall' if not kind else 'Splinters'
        if label in s.objects:continue
        rng=random.Random(7793+83*kind)
        g=newgeo()
        for i in range(27 if not kind else 18):
            angle=2*pi*rng.random()
            direction=V((cos(angle),-.076-rng.uniform(0,.177),sin(angle)))
            long=rng.uniform(.172,.486)
            side=V((-sin(angle),0,cos(angle)))
            r=rng.uniform(.004,.016) if not kind else rng.uniform(.007,.017)
            p=direction*(long*.71)
            col=rng.choice(['FFF5B8','FFC144','F5C336','FFB62E']) if not kind else rng.choice(['CA6D1F','FEB429','FFDC76','D88D34'])
            tail=p-direction*(long*(.61 if not kind else .068))
            top=p+direction*(long*.319 if not kind else .031)
            a=point(g,tail,fade(col,.711),None)
            point(g,p-side*r,col,None);point(g,p-Y*.012,col,None);point(g,p+side*r,col,None);point(g,top,col,None)
            g['f'].extend([(a,a+1,a+2),(a,a+2,a+3),(a+2,a+1,a+4),(a+3,a+2,a+4)])
        source=None
        for idx in range(n):
            col=s.collection.children['02  /  Line '+str(idx+1)]
            if idx==0:
                ob=geo_object(col,label,g,'Spore')
                source=ob
            else:ob=newobj(col,'L'+str(idx+1)+'_'+label,source.data)
            tracks={'location':[],'rotation_euler':[],'scale':[]}
            base=lane_base(idx)+V((4,.574,1.173))
            for u in lane_samples(start,frames,idx):
                f=clamp((u-(1.863 if not kind else 2.094))/(.314 if not kind else .529))
                t=(1-(1-f)**3)
                scale=(1.824 if kind else 1.068)*t*(1-smooth((f-.499)/.501))
                tracks['location'].append(tuple(base+V((.224*f if kind else .021*f,-.316*f if kind else -.028*f,.333*f-.777*f*f if kind else .046*f))))
                tracks['scale'].append((scale,scale,scale))
                tracks['rotation_euler'].append((.087*f,.379*f,.181*f))
            track_action(ob,'Crackle • '+ob.name,tracks)
