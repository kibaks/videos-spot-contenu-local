# python3 build/course/montage_vertical.py <dossier : scènes, carte_v.mp4, v_*.mov, son.f32> <sortie.mp4> : version 9:16 (image 1080 × 1280 en haut, messages dessous), même son que montage_v3.py
import sys,json,subprocess
D,O=sys.argv[1:3]; J=json.load(open('build/course/montage.json')); DUR=J['dur']
#        centre horizontal de l'image gardée, au début et à la fin du plan (0 à 1)
CX={'hd':(.47,.47),'entreprise':(.50,.56),'mine':(.66,.60),'marche2':(.44,.60),'peche3':(.33,.70),'okapi':(.46,.52),'parc':(.40,.50),'pont_ralenti':(.50,.56),'boulevard2':(.50,.50),'plante':(.46,.43),'montee':(.42,.50)}
N='fps=24,setsar=1,format=yuv420p,settb=AVTB'; I=[]; G=''
for i,(p,a,d) in enumerate(J['plans']):
    I+=['-i',f'{D}/{p}.mp4']; c0,c1=CX[p]; G+=f"[{i}:v]trim={a}:{a+d},setpts=PTS-STARTPTS,crop=w='trunc(ih*0.84375/2)*2':h=ih:x='clip(({c0}+({c1}-{c0})*t/{d})*iw-ow/2,0,iw-ow)':y=0,scale=1080:1280:flags=lanczos,unsharp=5:5:0.7:5:5:0,pad=1080:1920:0:0:color=0x0b2350,{N},tpad=stop_mode=clone:stop_duration=1,trim=0:{d},setpts=PTS-STARTPTS[c{i}];"
q=len(J['plans']); I+=['-i',D+'/carte_v.mp4']; G+=''.join(f'[c{i}]' for i in range(q))+f"concat=n={q}:v=1:a=0,{N}[f];[{q}:v]trim={J['carte_debut']},setpts=PTS-STARTPTS,eq=saturation=0.85:contrast=1.07:brightness=-0.01,colorbalance=rm=-0.03:bm=0.03,{N},tpad=stop_mode=clone:stop_duration=9[e];[f][e]xfade=transition=fade:duration={J['fondu']}:offset={J['carte']+J['carte_debut']},trim=0:{DUR}[v];"
for i,t in enumerate((0,13,26,39)): I+=['-i',f'{D}/v_{t}.mov']; G+=f'[{q+1+i}:v]settb=AVTB,setpts=PTS-STARTPTS[o{i}];'
G+=''.join(f'[o{i}]' for i in range(4))+'concat=n=4:v=1:a=0,format=argb[o];[v][o]overlay=eof_action=pass:format=auto,format=yuv420p[z]'; I+=['-f','f32le','-ar','48000','-ac','2','-i',D+'/son.f32']
subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error',*I,'-filter_complex',G,'-map','[z]','-map',f'{q+5}:a','-t',str(DUR),'-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',O],check=True); print('ok')
