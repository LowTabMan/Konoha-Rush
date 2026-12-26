"""Hand-drawn emblems in a local face plane. u right, v up, d toward the viewer."""
def sign(g,pos,u,v,kind,c,w=None,width=.095):
    u=V(u)
    v=V(v)
    def stroke(points,r=width):
        line(g,[V(pos)+u*x+v*y for x,y in points],r*min(u.length,v.length),c,w,n=6)
    if kind in ('leaf','tilted','steel','slash','ribbon','arm','waist','neck'):
        path=[]
        for i in range(33):
            t=i/32
            phi=2.35*pi*t-.18*pi
            d=.08+.84*t
            path.append((.039+d*cos(phi),.008+d*sin(phi)))
        stroke(path)
        stroke([(-.69,.06),(-1.04,-.78),(-.019,-.74)],.097)
        stroke([(.487,.748),(.991,1.119)],.103)
    if kind=='rain':
        for i in range(4):stroke([(-.853+.56*i,-.78),(-.78+.56*i,.81)])
    if kind=='mist':
        for i in range(4):
            x=-1.05+i*.61
            stroke([(x,.77),(x+.19,.41),(x-.02,-.24),(x+.193,-.75)])
    if kind=='stone':
        stroke([(-1.32,-.57),(-.72,.59),(.035,.59),(.55,-.56),(-1.32,-.57)])
        stroke([(.29,.2),(.965,.2),(1.4,-.54),(.52,-.54)])
    if kind in ('cloud','hood','spring'):
        for i in range(3):
            x=-.94+.74*i
            stroke([(x,-.55),(x+.445,.04),(x+.28,.62)])
    if kind=='oil':
        stroke([(-1.1,.8),(-.68,.54)])
        stroke([(-1.2,.25),(-.89,.058)])
        stroke([(-1.07,-.82),(-.722,-.36)])
        stroke([(-.35,-.73),(-.35,.49),(.927,.49),(.927,-.73),(-.35,-.73)])
        stroke([(-.29,-.076),(.931,-.076)])
        stroke([(.31,-.745),(.31,.97)])
    if kind in ('slash','rain','stone','mist','spring','hood'):stroke([(-2.41,.054),(2.41,-.023)],.075)
def protector(g,pos,kind,w='Head',size=1.,rot=None):
    if rot is None:rot=mathutils.Matrix.Identity(3)
    p=V(pos)
    x,y,z=[rot@a*size for a in (X,Y,Z)]
    gem(g,p,(.011*size,.119*size,.044*size),'545568',w,18,8,rot,.38)
    gem(g,p+x*.005,(.012*size,.116*size,.041*size),'C1BFC7',w,20,10,rot,.42)
    for k in (-1,1):
        for j in (-1,0,1):gem(g,p+x*.015+y*(k*.095)+z*(.023*j),(.0045*size,)*3,'484755',w,n=7,h=4)
    sign(g,p+x*.019,y*.028,z*.026,kind,'24212A',w)
def arc(g,p,u,v,c,r,weight=None,n=27):
    line(g,[V(p)+V(u)*cos(2*pi*i/n)+V(v)*sin(2*pi*i/n) for i in range(n+1)],r,c,weight,n=5)
def disc(g,o,u,v,c,w=None,n=24):
    polygon(g,[V(o)+V(u)*cos(i*2*pi/n)+V(v)*sin(i*2*pi/n) for i in range(n)],c,w)
