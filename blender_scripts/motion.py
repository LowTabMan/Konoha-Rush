"""Forward course solve. Supports are evaluated first. All rotations are absolute
frames before conversion to parent-relative quaternions on the native armature.
"""
def bell(u,k,width):return math.exp(-((u-k)/width)**2)
def Scurve(u,a,b):return smooth((u-a)/(b-a))
def phase_of(u):
    for i in range(len(PLANTS)-1):
        a,b=PLANTS[i],PLANTS[i+1]
        if a<=u<b:return i+(u-a)/(b-a)
    return 0 if u<-14 else len(PLANTS)-1
def natural(u):
    return sum(bell(u,k,.33) for k in (-6,0,4,7,12))
def step_height(k,sc,u):
    if k==2:return 1.59
    if k==6:return support(PADS[3],u)+.613*sc
    depth={-8:.725,-6:.638,0:.627,4:.556,7:.676,10:.72,12:.639,18:.782,19:.961}.get(k,.827)
    return support(pad_for(k),u)+depth*sc
def lift(u,sc):
    ph=phase_of(u)
    i=min(int(ph),len(PLANTS)-2)
    a,b=PLANTS[i],PLANTS[i+1]
    d=(u-a)/(b-a)
    z0=step_height(a,sc,u)
    z1=step_height(b,sc,u)
    if a==18:return lerp(z0,z1,smooth(d))+.024*sin(pi*d)**2
    dep=.186
    def edge(k,z):
        if k==2:return 1.64
        if k==6:return support(PADS[3],u)+.61*sc
        return support(pad_for(k),u)+(.842 if k in (0,-6,4,7,12) else .862)*sc
    e0=edge(a,z0)
    e1=edge(b,z1)
    m0=.34 if a not in (2,6) else .11
    m1=-.34 if b not in (2,6) else -.11
    height={-8:.624,0:.411,2:.61,5:.286,6:.164,10:.635}.get(a,.114)
    if a in (0,10,-8):m0=1.38
    if b in (4,-6,12):m1=-1.52
    if a==5:m0=.74
    if b==7:m1=-1.64
    def cubic(y0,y1,t,m,n):
        return lerp(y0,y1,smooth(t))+t*(1-t)*((1-t)*m-t*n)
    if u<a+dep:return cubic(z0,e0,(u-a)/dep,0,m0*dep)
    if u>b-dep:return cubic(e1,z1,(u-b+dep)/dep,m1*dep,0)
    span=(b-a)-2*dep
    p=(u-a-dep)/span
    top=.5*(e0+e1)+height+.14*abs(e0-e1)
    if p<.5:return cubic(e0,top,2*p,m0*span*.5,0)
    return cubic(top,e1,2*p-1,0,m1*span*.5)
def ground_pose(k,u,s,sc):
    if k==2:
        return V((4.,.6-.09*sc,1.173)),Rx(pi/2)
    pad=pad_for(k)
    x=k*2-.031*sc
    if k==18 and u>18.6:x=36-.031*sc
    if k==19:x=38+.075*sc
    return V((x,sideflow(x)+s*.126*sc,support(pad,u)+.09*sc)),Rz(heading(x))
def contact_radius(k):
    if k==2:return .125
    if k==6:return .108
    if k in (0,-6,4,7,12):return .152
    return .132
def soft_cap(a,maxlen,margin=.009):
    if a.length<=maxlen-margin:return a
    return a.normalized()*(maxlen-margin*math.exp(-(a.length-maxlen+margin)/margin))
def two_link(origin,target,a,b,pole,arm=False):
    reach=target-origin
    axis=reach.normalized()
    d=min(a+b-.00005,max(.052,reach.length))
    along=(a*a-b*b+d*d)/(2*d)
    normal=pole.cross(axis).normalized()
    front=axis.cross(normal)
    elbow=origin+axis*along+front*math.sqrt(max(.0,a*a-along*along))
    if arm:normal=-normal
    def basis(v):
        z=-v.normalized()
        return mathutils.Matrix((normal.cross(z),normal,z)).transposed()
    return basis(elbow-origin),basis(origin+axis*d-elbow)
def foot_pose(u,s,hip,sc):
    # The supporting ankle lives in the floor or trunk frame. Only swing targets are limited.
    times=[k for i,k in enumerate(PLANTS) if (1 if i%2==0 else -1)==s and k!=6]
    if s<0:times=[-15]+times
    if s>0:times=times+[19.052]
    a=times[0]
    b=times[1]
    for j in range(len(times)-1):
        if times[j]<=u:
            a=times[j];b=times[j+1]
    if u>=19 or (u>=18.92 and s>0):
        p,r=ground_pose(19,u,s,sc)
        if s>0:p.x=37.805
        return p,r
    a0=a+contact_radius(a)
    b0=18.92 if b>19 else b-contact_radius(b)
    if a>=-14 and u<=a0:return ground_pose(a,u,s,sc)
    if u>=b0 and b<=19:return ground_pose(b,u,s,sc)
    f=clamp((u-a0)/(b0-a0))
    # Heel lift, folded recovery, knee drive, sole presentation.
    flight=smooth((f-.25)/.57)
    dx=lerp(-.565,.43,flight)-.084*sin(f*2*pi)
    dz=-.562+.256*sin(f*pi)
    pitch=.97*(1-smooth((f-.36)/.49))-.15*bell(f,.86,.12)
    dy=.039*s
    if a==0 or b==4 or a==2 or b==2:
        dz+=.105*sin(f*pi)
        dy+=s*.086*sin(f*pi)
        dx-=.105*sin(f*pi)
    if 4.5<u<7.75:
        vault=bell(u,6,.687)
        dz=lerp(dz,.172 if s==1 else -.078,vault)
        dx=lerp(dx,-.716 if s<0 else -.359,vault)
        dy+=vault*(.18 if s<0 else .44)
        pitch+=vault*.56
    if u>18:
        dz=lerp(dz,-.788,Scurve(u,18.3,18.97))
        dx=lerp(dx,-.255,Scurve(u,18.3,18.92))
        pitch*=1-Scurve(u,18.36,18.96)
    q=hip+Rz(heading(u*2))@V((dx,dy,dz))*sc
    rot=Rz(heading(u*2))@Ry(pitch)@Rz(.079*s*sin(pi*f))
    if a>=-14 and u<a0+.41:
        g,r=ground_pose(a,u,s,sc)
        t=smooth((u-a0)/.41)
        q=g.lerp(q,t)
        rot=r.to_quaternion().slerp(rot.to_quaternion(),t).to_matrix()
    catch_window=.624 if b==7 else .50
    if u>b0-catch_window:
        g,r=ground_pose(min(b,19),u,s,sc)
        if b>19:
            g.x=37.805
            b0=18.92
        t=smooth((u-b0+catch_window)/catch_window)
        q=q.lerp(g,t)
        rot=rot.to_quaternion().slerp(r.to_quaternion(),t).to_matrix()
    # While rotating away from a shelf, clear both corners of the boot.
    for pad in PADS:
        if pad[1]*2-.14<q.x<pad[2]*2+.079:
            clear=max(.09*rot[2][2]+.063*abs(rot[2][1])+max(.191*(-rot[2][0]),.079*rot[2][0]),0.)
            q.z=max(q.z,support(pad,u)+clear*sc)
    if abs(q.x-4)<.70:q.y=min(q.y,.6-sc*(.09*abs(rot[1][2])+.064*abs(rot[1][1])+.18*abs(rot[1][0])))
    # Fade the swing limiter out before planting. A constant soft limit
    # would substitute a slightly bent leg immediately before the final hold.
    zone=smooth((b0-u)/.286) if b>=19 else 1.
    margin=lerp(.005*sc,.119,zone)
    return hip+soft_cap(q-hip,.907*sc,margin),rot
def pose(h,u,t,winner=True):
    sc,w=proportions(h)
    head,hip,sho=mounts(h)
    phase=phase_of(u)
    stride=cos(pi*phase-.34)
    away=sin(pi*phase-.34)
    land=natural(u)
    vault=bell(u,6,.523)
    wall=bell(u,2,.61)
    coast=Scurve(u,18,19)
    cheers=smooth((t-13.5)/.43) if winner else 0
    rest=0 if winner else smooth((t-13.4)/.56)
    v=1-coast
    yaw=heading(2*u)
    # The wall-kick is loaded on the ball of the foot. Keep the centre of mass
    # to the free side, especially when carrying a wide blade or split coat.
    shy=.132 if w<.94 else (.276 if w>1.12 else .192)
    root=V((2*u,sideflow(u*2)+.028*stride-shy*wall+.078*vault,lift(u,sc)-.117*wall))
    if u>18:root.x-=.109*smooth(u-18)
    hiprot=Rz(yaw-stride*.137*v)@Ry((.225+.104*land+.425*vault)*v)@Rx((.041*stride-.095*wall+.18*vault)*v)
    leap=bell(u,-7,.6)+bell(u,1,.56)+bell(u,3,.6)+bell(u,11,.57)
    crouch=(.79+.092*sin(h['id']*1.7)+.088*abs(away)+.343*land-.286*leap-.235*wall+.57*vault)*v
    torso=Rz(yaw+(.211*stride-.215*wall-.43*vault)*v)@Ry(crouch)@Rx((-.104*away+.44*vault-.28*wall)*v)
    neck_r=Rz(yaw+(.1*stride+.167*wall)*v)@Ry(crouch*.52)@Rx((.53*vault-.108*wall)*v)
    gaze=.15*sin(1.33*t+h['id']*.8)+.33*bell(u,1.36,.62)-.29*bell(u,5.55,.47)
    hr=Rz(yaw+gaze)@Ry(.068+.085*sin(pi*phase)*v+.2*land+.25*vault-.08*wall-.23*cheers+.27*rest)@Rx(.18*vault-.123*wall+.057*sin(2*t))
    chest=root+hiprot@Z*.14*sc
    # Reach limit from the currently planted boot, evaluated before the spine.
    for i,k in enumerate(PLANTS):
        if abs(u-k)<.26 and k not in (2,6):
            sign=1 if i%2==0 else -1
            q,r=ground_pose(k,u,sign,sc)
            joint=root+hiprot@Y*(sign*hip*sc)
            height=q.z+math.sqrt(max(.06,(.897*sc)**2-(joint.x-q.x)**2-(joint.y-q.y)**2))-(joint.z-root.z)
            root.z-=max(0,root.z-height)*(1-smooth((abs(u-k)-contact_radius(k))/.084))
    if abs(u-2.)<.44:
        joint=root+hiprot@Y*hip*sc
        target=ground_pose(2,u,1,sc)[0]
        offset=target-joint
        helpful=math.sqrt(max(.055,(.894*sc)**2-offset.z**2-offset.x**2))
        root.y+=max(0.,offset.y-helpful)*(1.-smooth((abs(u-2.)-.129)/.205))
    if u>18.68:
        # Keep the second foot inside reach as well, including the final brace.
        for sign,xplant,landmark in ((1,37.805,18.92),(-1,38+.075*sc,18.868)):
            joint=root+hiprot@Y*(sign*hip*sc)
            dz=support(PADS[-1],u)+.09*sc+math.sqrt(max(.2,(.897*sc)**2-(joint.x-xplant)**2-(joint.y-sign*.126*sc)**2))-joint.z
            root.z+=min(0,dz)*Scurve(u,landmark-.145,landmark)
    chest=root+hiprot@Z*.14*sc
    if abs(u-6)<.52:
        # Tilt the girdle into the catch, drive shoulder height from palm reach.
        load=1-smooth((abs(u-6)-.12)/.40)
        shoulder=chest+torso@V((0,-sho,.305))*sc
        base=support(PADS[3],u)
        horizontal=(shoulder.x-12.113)**2+(shoulder.y+.256)**2
        ceiling=base+.035*sc+math.sqrt(max(.021,(.579*sc)**2-horizontal))
        target_z=base+(.558+.016*(1-bell(u,6,.123)))*sc
        dz=target_z-ceiling
        target_z-=.5*(math.sqrt(dz*dz+.00011)+dz)*(1-smooth((abs(u-6)-.114)/.13))
        correction=(target_z-shoulder.z)*load
        chest.z+=correction
        root.z+=correction
    neck=chest+torso@Z*.32*sc
    rots={'Path':mathutils.Matrix.Identity(3),'Pelvis':hiprot,'Loadout':hiprot,'Spine':torso,'Neck':neck_r,'Head':hr}
    if h['no'] in (22,23,30):
        pitch=.558 if h['no']==22 else .319
        rots['Loadout']=hiprot@Rx(-pitch*bell(u,2.1,.716))
    # The long lower locks rise as the sage's shoulders drive up from the hand plant.
    mane_lift=.112*bell(u,6.615,.672) if h['no']==9 else 0
    rots['Slipstream']=hr@Ry(.058*sin(t*12-.6)+.165*natural(u-.17)+.067*leap-.42*coast+mane_lift)@Rz(.08*sin(6.7*t+.33*h['id']))
    rots['Tailcoat']=Rz(yaw+.132*stride*v)@Ry((.578+.076*sin(t*12.3)+.121*natural(u-.18)+.288*bell(u,6.31,.861))*v-.143*cheers)@Rx(.079*sin(8*t))
    for sign,k in ((1,'.L'),(-1,'.R')):
        joint=root+hiprot@Y*(sign*hip*sc)
        q,r=foot_pose(u,sign,joint,sc)
        pole=Rz(yaw)@V((1,.128*sign+.46*vault+.15*wall,.05))
        if sign>0:pole.y-=.406*wall
        thigh,calf=two_link(joint,q,.455*sc,.455*sc,pole)
        rots['Thigh'+k]=thigh
        rots['Calf'+k]=calf
        rots['Sole'+k]=r
        shoulder=chest+torso@V((0,sign*sho,.305))*sc
        # Low drive, striking arm opposite the knee. The outer hand catches the short crest.
        pump=cos(pi*phase+.69)*sign
        angle=.714+pump*.944-.18*land+.27*leap
        spread=.199+.151*leap+.187*wall+.36*land
        if sign>0:
            spread+=.84*vault
            angle+=.863*vault
            angle=lerp(angle,.13-2.85*cheers+.32*rest,coast)
        else:
            angle=lerp(angle,.16-.46*cheers,coast)
        spread=lerp(spread,.22+.22*cheers,coast)
        elbow=(.91-.54*pump-.21*leap-.363*land)*v+.19+.28*coast+.84*rest
        upper=Rz(yaw+.12*stride)@Ry(angle)@Rx(sign*spread)
        lower=upper@Ry(-elbow)@Rx(-sign*.126)
        fingers=lower@Ry(-.108)
        load=0.
        if sign<0:
            load=1-smooth((abs(u-6)-.139)/.441)
            if load>0:
                rise=.191*smooth((abs(u-6)-.108)/.214)
                target=V((12.113,-.256,support(PADS[3],u)+(.035+rise)*sc))
                target=shoulder+soft_cap(target-shoulder,.602*sc)
                ra,rb=two_link(shoulder,target,.315*sc,.29*sc,V((-.74,-.85,.73)),True)
                upper=upper.to_quaternion().slerp(ra.to_quaternion(),load).to_matrix()
                lower=lower.to_quaternion().slerp(rb.to_quaternion(),load).to_matrix()
                fingers=fingers.to_quaternion().slerp(Ry(-pi/2).to_quaternion(),load).to_matrix()
        rots['Arm'+k]=upper
        rots['Fore'+k]=lower
        rots['Hand'+k]=fingers
        rots['Fingers'+k]=fingers@Ry(-(.65+.262*sin(2*pi*u)+.394*cheers)*(1-load))
        rots['Silk'+k]=hr@Ry(.144*sin(14*t+1.6*sign)+.17*natural(u-.18)-.085)@Rz(.115*sin(8*t+.7*sign))
        rots['Blink'+k]=hr
    return root,rots
def bake_runner(rig,h,lane,offset,count,first=1):
    rig.location=lane_base(lane)
    sc,w=proportions(h)
    table=[]
    tracks={}
    for b in rig.data.bones:
        rest=b.matrix_local.to_3x3()
        name=b.name
        table.append((name,rest.inverted(),rest,b.parent.name if b.parent else '', 'pose.bones["'+name+'"].'))
    for i in range(count):
        t=lane_time((i+offset)/60,lane)
        u=clock(t)
        root,rots=pose(h,u,t,lane==0)
        for name,inv,rest,parent,path in table:
            rot=rots[name]
            if parent:rot=rots[parent].transposed()@rot
            q=(inv@rot@rest).to_quaternion()
            quat_sample(tracks,path+'rotation_quaternion',q)
            if name=='Loadout':tracks.setdefault(path+'location',[]).append((0,0,0))
            if name=='Path':tracks.setdefault(path+'location',[]).append(tuple(inv@root))
            if name.startswith('Blink'):
                blink=.96*max(bell(t,a+.037*(h['id']%5),.043) for a in (1.42,3.8,5.3,7.77,10.43,12.83))
                tracks.setdefault(path+'scale',[]).append((1,1,1-blink))
    act=track_action(rig,h['name']+' • Canopy run',tracks,first)
    return act
