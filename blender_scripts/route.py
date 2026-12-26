"""One metric course shared by Blender and the web player. Beat = two metres."""
PADS=[('Gate',-15.35,-7.59,.18,.67),('Spring',-6.49,.42,0,.62),('Catch',3.56,5.51,-.47,.48),('Palm',5.81,6.42,.09,.55),('Reed',6.55,10.43,-.47,.53),('Crown',11.54,20.66,.08,.72)]
PLANTS=[-14,-13,-12,-11,-10,-9,-8,-6,-5,-4,-3,-2,-1,0,2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19]
# Progress at the edit points and the tangent in beats per second.
CLOCK=[(0,-14,2.52),(2.12,-8,2.96),(4,-2.62,2.85),(5,0,2.04),(6.33,2,1.35),(7.7,4,1.5),(9,6,1.66),(10,8.52,3.05),(11.16,12,2.9),(13.1,18,3.1),(13.61,19,0),(14,19,0)]
def clock(t):
    if t<0:return -14+2.52*t
    for i in range(len(CLOCK)-1):
        a,b,v=CLOCK[i]
        c,d,z=CLOCK[i+1]
        if t<=c:
            f=(t-a)/(c-a)
            return lerp(b,d,smooth(f))+(c-a)*f*(1-f)*((1-f)*v-f*z)
    return 19.
def lane_time(t,lane):
    # Three coached lines in the demonstration, all using identical event timing internally.
    if lane==0:return t
    drift=[0,-.17,.23,-.27,.14,-.34][lane]
    p=t*.94+lane*.86
    lead=.14*sin(p)+drift*cos(t*1.41+lane)
    lead=lerp(lead,[0,-.191,-.283,-.072,-.146,-.31][lane],smooth((t-11.81)/1.23))
    return t+lead*smooth(t/.9)*smooth((14-t)/1.4)
def sideflow(x):
    # The long approach and home run describe a continuous S. The palm shelf and trunk
    # keep a straight local frame for hand and vertical foot constraints.
    if -28<x<-6:t=(x+28)/22
    elif 14<x<36:t=(x-14)/22
    else:return 0.
    return 1.54*sin(t*pi*2)*sin(t*pi)
def heading(x):return math.atan((sideflow(x+.012)-sideflow(x-.012))/.024)
def lane_base(lane):
    return V((0,2.78*lane,1.02*lane))
def pad_for(k):
    for pad in PADS:
        if pad[1]<=k<=pad[2]:return pad
    return None
def bend(pad,u):
    result=0
    for k in PLANTS:
        if pad[1]<=k<=pad[2]:
            d=u-k
            load=.115 if k in (0,4,7,12,-6) else .045
            result+=load*(-math.exp(-((d-.036)/.156)**2)+.32*math.exp(-((d-.35)/.205)**2)-.08*math.exp(-((d-.68)/.25)**2))
    return result
def support(pad,u):return pad[3]+bend(pad,u)
def lane_samples(start,count,lane):
    return [clock(lane_time((i+start)/60,lane)) for i in range(count)]
def track_pads(obs,idx,start,count):
    us=lane_samples(start,count,idx)
    for j,pad in enumerate(PADS):
        ob=obs[j]
        b=lane_base(idx)
        track_action(ob,'Spring • '+ob.name,{'location':[tuple(b+Z*support(pad,u)) for u in us]})
    for j,leaf in enumerate(obs[len(PADS):]):
        if 'takeoff' not in leaf:continue
        k=int(leaf['takeoff'])
        b=lane_base(idx)+V((k*2,sideflow(2*k),pad_for(k)[3]))
        tracks={'location':[],'rotation_euler':[],'scale':[]}
        for u in us:
            t=clamp((u-k-.025)/1.04)
            tracks['location'].append(tuple(b+V((.28*t,-.52*t,1.9*t-1.72*t*t))))
            tracks['rotation_euler'].append((t*.65,t*.23,t*.77))
            tracks['scale'].append((smooth(t/.21)*(1-smooth((t-.52)/.48)),)*3)
        track_action(leaf,'Gust • '+leaf.name,tracks)
