"""One uninterrupted witness and a keyed 35 mm tracking head."""
def camera_state(t,side=False):
    u=clock(t)
    h=lift(u,1)
    x=u*2
    if side:
        # Parallel follow. Elevation keeps three separate lines in the frame.
        z=.8+1.12*bell(u,2,1.56)-.33*Scurve(u,3,4)+.48*Scurve(u,10,12)+.61*(bell(u,11,.83)+bell(u,-7,.89))
        aim=V((x+.05,2.52+sideflow(x),z+1.06))
        return aim+V((7.51,-8.56,4.45)),aim,0
    # Choreographed dolly paths. Small human follow lag, not a per-stride head lock.
    avg=.20*(lift(clock(t-.16),1)+lift(clock(t+.16),1))+.6*h
    aim=V((x+.26,.12+sideflow(x),avg+.19))
    shake=.044*sum(bell(u,k,.27) for k in (-6,0,4,7,12))*sin(55*t)
    if t<1.78:
        a=t/1.78
        aim.y+=1.02*a
        arm=V((4.62+1.12*a,-2.14-1.42*a,.34-1.02*a))
        roll=.031-.08*a
    elif t<3.12:
        a=(t-1.78)/1.34
        # Recede above the first break. All four launch arcs can be compared at once.
        aim.y+=4.79-.69*a
        aim.z+=1.31
        arm=V((-14.81+1.12*a,-3.02+6.67*a,3.98-1.311*a))
        roll=-.038+.091*a
    elif t<4.64:
        a=(t-3.12)/1.52
        aim.y+=.21
        # Leave space for the calf and full sandal at maximum forward reach.
        aim.z+=.049
        arm=V((3.41,-2.48-a*.86,.062-.79*a))*1.088
        roll=.091-.167*a
    elif t<5.72:
        a=(t-4.64)/1.08
        aim.y+=.63
        arm=V((1.08-a*3.19,-4.73-a*1.6,.03+1.78*a))
        roll=-.035+.13*a
    elif t<6.97:
        a=(t-5.72)/1.25
        aim.y+=.099
        aim.z-=.096
        arm=V((3.66+.48*cos(a*pi),-2.192+1.411*sin(a*pi),1.44-1.11*a))
        roll=.126-.221*a
    elif t<8.23:
        a=(t-6.97)/1.26
        arm=V((3.14-a*.81,-3.72-a*.34,1.02-1.55*a))
        roll=-.104+.132*a
    elif t<9.54:
        a=(t-8.23)/1.31
        arm=V((.04-a*1.82,-4.34,.375+2.24*a))
        aim.z-=.081
        roll=.043-.162*a
    elif t<11.63:
        a=(t-9.54)/2.09
        aim.y+=3.59
        aim.z+=1.19
        arm=V((9.62-a*1.53,-11.63+a*1.27,6.1-a*4.01))
        roll=-.048+.108*a
    elif t<12.66:
        a=(t-11.63)/1.03
        aim=V((x+2.42-.41*a,4.117,3.74))
        arm=V((-18.89+1.16*a,-3.78-1.51*a,2.025-.73*a))
        roll=.031-.063*a
    elif t<13.36:
        a=(t-12.66)/.7
        aim=V((x+.094,.139,avg+.057))
        arm=V((5.15,-.502-.308*a,.646-.902*a))
        roll=.035-.058*a
    else:
        a=smooth((t-13.36)/.64)
        aim=V((x-.11,.07,1.31+.128*a))
        arm=V((3.27-.32*a,-1.47+.241*a,.27-.72*a))
        roll=-.013+.033*a
    aim.z+=shake
    return aim+arm,aim,roll+shake*.25
def shoot(s,lamps,start,count):
    for side in (True,False):
        label='Witness' if side else 'Tracking'
        cam=s.objects.get(label) or shot(lamps,label,39 if side else 35)
        tracks={'location':[]}
        for j in range(count):
            p,t,r=camera_state((start+j)/60,side)
            look(cam,p,t,r)
            tracks['location'].append(tuple(p))
            quat_sample(tracks,'rotation_quaternion',cam.rotation_quaternion.copy())
        track_action(cam,'Film • '+label,tracks)
        s.camera=cam
    for name,t in [('Start',0),('Broken path',2.12),('Launch',5),('Wall step',6.33),('Compression',7.7),('Palm turn',9),('Bough jump',11.16),('Finish',13.1),('Salute',13.93)]:
        f=round(t*60)-start+1
        if 1<=f<=count:s.timeline_markers.new(name,frame=f)
    s.frame_set(1)

def review_cameras(s,lamps,start,count,n=3):
    for i in range(n):
        name='Contact_'+str(i+1)
        cam=s.objects.get(name) or shot(lamps,name,36)
        cam.data.sensor_fit='VERTICAL'
        cam.data.sensor_height=36
        tracks={'location':[]}
        for j in range(count):
            t=lane_time((start+j)/60,i)
            u=clock(t)
            z=.74*lift(u,1)+.13*(lift(clock(t-.16),1)+lift(clock(t+.16),1))
            focus=lane_base(i)+V((2*u+.044,sideflow(2*u),z+.04))
            kick=bell(u,2,1.18)
            azimuth=.325-1.524*kick
            radius=4.36 if i else 4.12
            pos=focus+V((sin(azimuth)*radius,-cos(azimuth)*radius,.62+.171*kick))
            focus.y+=.13*kick
            look(cam,pos,focus)
            tracks['location'].append(tuple(pos))
            quat_sample(tracks,'rotation_quaternion',cam.rotation_quaternion.copy())
        track_action(cam,'Uncut • '+name,tracks)
    s.frame_set(1)


def atlas(s,lights):
    camera=s.objects.get('Canopy view') or shot(lights,'Canopy view',30)
    camera.data.type='ORTHO'
    camera.data.ortho_scale=82.
    look(camera,(4.58,-.52,10.43),(5.4,4.14,.21))
    camera['guide']='Aerial survey. Turn off Hanging gardens for a clearer overhead trail.'
    return camera
