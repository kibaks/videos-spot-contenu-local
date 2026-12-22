# Découpe les clips Wan2.2 (agrandis en 1920x1056) en images 25 i/s pour le moteur. Si la scène dure plus longtemps
# que le clip, léger ralenti par fondu d'images (pas d'interpolation de mouvement, qui déformait l'image). Sortie : story/frames/<nom>/0001.jpg … + count.txt
import json, os, subprocess, glob, shutil, sys
ONLY = set(sys.argv[1:])  # noms de clips à traiter (tous si vide)
B = os.path.dirname(os.path.abspath(__file__))
fr = json.load(open(os.path.join(B, 'i18n/fr.json'), encoding='utf8'))
sl, st, dur = fr['scenelist']['story90'], fr['scenetimes']['story90'], fr['durs']['story90']
need = {}
for i, sc in enumerate(sl):
    ex = sc[3] if len(sc) > 3 else {}
    if ex.get('clip'):
        end = st[i + 1] if i + 1 < len(st) else dur
        need[os.path.basename(ex['clip'])] = (end - st[i]) + 1.0   # + fondu de sortie
for f in sorted(glob.glob(os.path.join(B, 'story/clips/*.mp4'))):
    n = os.path.basename(f)[:-4]
    if ONLY and n not in ONLY: continue
    d = os.path.join(B, 'story/frames', n); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    cd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    k = max(1.0, need.get(n, cd) / cd)
    vf = 'scale=1920:-2:flags=lanczos,fps=25' if k <= 1.02 else f'setpts={k:.3f}*PTS,framerate=fps=25,scale=1920:-2:flags=lanczos'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-vf', vf, '-q:v', '2', os.path.join(d, '%04d.jpg')], check=True)
    cnt = len(glob.glob(os.path.join(d, '*.jpg'))); open(os.path.join(d, 'count.txt'), 'w').write(str(cnt))
    print(f'{n}: clip {cd:.2f}s, scène {need.get(n, 0):.2f}s, ralenti x{k:.2f}, {cnt} images')
