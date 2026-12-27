# coupe.py <video du film> <lg|fr> <suffixe> <dossier> : capsules découpées dans le film, son propre à chaque capsule
import json,subprocess,sys; V,lg,suf,O=sys.argv[1:]; import os; S=os.environ['TRAVAIL']; e='' if lg=='fr' else '_'+lg; C=json.load(open(os.path.dirname(os.path.abspath(__file__))+f'/film{e}.json'))['cuts']; F=C['film']; t={s['n']:s['t0'] for s in F['scenes']}; noms=[s['n'] for s in F['scenes']]; P=[]
for c,b in dict(entreprise='entreprise',marches='marches',emploi='emploi',achats='achats',plan='capital').items():
    f0=round((t[c]+.05)*25); f1=round(t[noms[noms.index(b)+1]]*25); f2=round(t['date']*25); o=f'{O}/capsule_{c}{e}_{suf}.mp4'
    P.append((c,o,subprocess.Popen(['ffmpeg','-y','-loglevel','error','-i',V,'-i',f'{S}/mix{e}_cap_{c}.wav','-filter_complex',f'[0:v]split[u][v];[u]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS[x];[v]trim=start_frame={f2},setpts=PTS-STARTPTS[y];[x][y]concat=n=2:v=1[z]','-map','[z]','-map','1:a','-r','25','-threads','2','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',o])))
for c,o,p in P:
    assert p.wait()==0; d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout); print(c,round(d,2),C['cap_'+c]['dur'],flush=True)
