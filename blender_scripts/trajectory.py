"""High-rate evaluation of the analytical solve before frame sampling.
The native, evaluated 60 Hz vertex pass and the 120 Hz joint pass are separate.
"""
import bpy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for mod in 'geometry route tailor motion'.split():
    f=ROOT/'blender_scripts'/(mod+'.py')
    exec(compile(f.read_text(encoding='utf-8'),str(f),'exec'),globals())

def run(h,first,last,samples):
    chains={a:b for a,b,*_ in joints(h)}
    p0=None
    prev={}
    peak={}
    tops={}
    flicks=[]
    for it in range((first-1)*samples,(last-1)*samples+1):
        t=it/samples/60.
        u=clock(t)
        root,rots=pose(h,u,t)
        if p0 is not None:
            v=(root-p0)*60*samples
            if 'root' not in peak or peak['root'][0]<v.length:peak['root']=[v.length,t*60+1]
        p0=root
        for key,m in rots.items():
            parent=chains[key]
            if not parent or key.startswith(('Silk','Blink')):continue
            rr=(rots[parent].transposed()@m).to_quaternion()
            if key in prev:
                angle=math.degrees(2*math.acos(min(1.,abs(rr.dot(prev[key])))))*samples
                if key not in peak or peak[key][0]<angle:peak[key]=[round(angle,4),round(t*60+1,3)]
                if angle>40.:
                    flicks.append([key,round(t*60+1,3),round(angle,3)])
            prev[key]=rr
    return dict(name=h['name'],peaks=peak,review=flicks)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    people=json.loads((ROOT/'src'/'racers.json').read_text(encoding='utf8'))
    res=[run(h,*map(int,args[1:4])) for h in people if len(args)==4 or str(h['no']) in args[4:]]
    (ROOT/args[0]).write_text(json.dumps(res,indent=2),encoding='utf8')
    peaks=sorted([(j[0],j[1],key,value['name']) for value in res for key,j in value['peaks'].items() if key!='root'],reverse=True)
    print('10 largest local rotations (deg per reference frame, frame ID, bone, racer)',peaks[:10])
    print('max root speed',max((v['peaks']['root'][0],v['peaks']['root'][1],v['name']) for v in res))
