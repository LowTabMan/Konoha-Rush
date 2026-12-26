"""Offline delivery, sequential EEVEE passes then verified, silent H.264.
No image manipulation or 2D motion. All four sources are Blender frame sequences.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FULL = 'tournament_final_showcase'
SIDE = 'contact_side_check'
CAMERAS = ['Tracking','Contact_1','Contact_2','Contact_3']

def run(*cmd):
    print('>', *cmd, flush=True)
    subprocess.run([str(x) for x in cmd], cwd=ROOT, check=True)

def contiguous(folder, first, last):
    for i in range(first, last+1):
        p = folder / ('%04d.png' % i)
        if not p.exists():
            raise FileNotFoundError(p)
        with p.open('rb') as f:
            if f.read(8) != b'\x89PNG\r\n\x1a\n':
                raise ValueError(f'Bad PNG signature in {p}')
            f.seek(-8, 2)
            if f.read(4) != b'IEND':
                raise ValueError(f'Incomplete frame {p}')

def encode(a, folder, name):
    side = name == SIDE
    first, last = (241,600) if side else (1,840)
    fps, frames = 60, last-first+1
    tmp = folder/(name+'.mp4')
    args = [a.ffmpeg,'-hide_banner','-loglevel','error','-xerror','-y']
    for cam in (CAMERAS[1:] if side else CAMERAS[:1]):
        contiguous(folder/cam, first, last)
        args.extend(['-framerate',fps,'-start_number',first,'-i',folder/cam/'%04d.png'])
    convert = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    if side:
        args.extend(['-filter_complex','[0:v][1:v][2:v]hstack=inputs=3,'+convert])
    else:
        args.extend(['-vf',convert])
    run(*args, '-frames:v',frames,'-an','-c:v','libx264','-preset','medium','-crf',14,
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
        '-pix_fmt','yuv420p','-profile:v','high','-level','4.2','-movflags','+faststart',
        '-threads',8,tmp)
    streams = json.loads(subprocess.check_output([a.ffprobe,'-v','error','-show_entries',
        'stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt',
        '-of','json',tmp]))['streams']
    assert len(streams)==1
    stream = streams[0]
    assert stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
    assert (stream['width'],stream['height'],stream['r_frame_rate'])==(1920,1080,'60/1')
    assert int(stream['nb_frames'])==frames and abs(float(stream['duration'])-frames/fps)<.0001
    run(a.ffmpeg,'-hide_banner','-loglevel','error','-xerror','-i',tmp,'-f','null','-')
    poster = folder/(name+'.jpg')
    run(a.ffmpeg,'-hide_banner','-loglevel','error','-y','-ss',2.34 if side else 5.22,
        '-i',tmp,'-frames:v',1,'-q:v',2,poster)
    out = ROOT/'public'/'videos'
    out.mkdir(exist_ok=True,parents=True)
    for result in (tmp,poster):
        shutil.copyfile(result, out/(result.name+'.tmp'))
        (out/(result.name+'.tmp')).replace(out/result.name)
    print('Verified',name,stream,flush=True)

def render(a):
    folder=(ROOT/'.work'/a.folder).resolve()
    if not folder.is_relative_to((ROOT/'.work').resolve()) or folder==(ROOT/'.work').resolve():
        raise ValueError('Choose a subfolder under .work')
    folder.mkdir(parents=True,exist_ok=True)
    if not a.encode_only:
        for i, cam in enumerate(CAMERAS):
            if (i and a.only=='full') or (not i and a.only=='side'):
                continue
            run(a.blender, '--background','--offline-mode','--disable-autoexec',
                 ROOT/a.blend,'--python-exit-code',1,'--python',ROOT/'blender_scripts'/'studio.py',
                 '--','render',a.folder,cam,24 if i else 32,241 if i else 1,600 if i else 840)
    if a.only!='side':
        encode(a, folder, FULL)
    if a.only!='full':
        encode(a, folder, SIDE)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default=os.getenv('BLENDER','blender'))
    p.add_argument('--ffmpeg',default=os.getenv('FFMPEG','ffmpeg'))
    p.add_argument('--ffprobe',default=os.getenv('FFPROBE','ffprobe'))
    p.add_argument('--blend',default='naruto_tournament_final.blend')
    p.add_argument('--folder',default='render',help='Use a new name after each scene edit. Existing frames are resumed.')
    p.add_argument('--only',choices=('full','side','both'),default='both')
    p.add_argument('--encode-only',action='store_true')
    render(p.parse_args())
