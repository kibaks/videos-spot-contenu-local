import json, subprocess, numpy as np, soundfile as sf
SR=48000; fr=json.load(open('i18n/fr.json',encoding='utf8'))
for cut in ['main90','tv30','caps15']:
    dur=fr['durs'][cut]; sc=fr['scenetimes'][cut]; logo=sc[-1]+fr['sceneextra'][cut]['logoAt']+0.4
    subprocess.run(['python3','music_trad.py',str(dur),json.dumps(sc[1:]),str(round(logo,2)),f'tts/trad_{cut}.wav'],check=True)
    m,_=sf.read(f'tts/trad_{cut}.wav',dtype='float32'); v,_=sf.read(f'tts/voix_{cut}.wav',dtype='float32')
    n=min(len(m),len(v)); m=m[:n]; v=v[:n]
    act=np.zeros(n,np.float32)
    for a,b in fr['subtimes'][cut]: act[int(max(0,a-0.25)*SR):int(min(n/SR,b+0.1)*SR)]=1
    k=int(0.4*SR); act=np.convolve(act,np.ones(k)/k,'same'); g=1-act*(1-10**(-10/20))
    on=act>0.5; mix=m*g[:,None]*0.75+v[:,None]
    rv=np.sqrt((v[on]**2).mean()); rm=np.sqrt(((m.mean(1)*g*0.75)[on]**2).mean())
    sf.write(f'tts/mixt_{cut}.wav', mix, SR)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'tts/mixt_{cut}.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',f'../livrables/audio/mix_voix_feminine_musique_trad_{cut}.wav'],check=True)
    subprocess.run(['cp',f'tts/trad_{cut}.wav',f'../livrables/audio/musique_traditionnelle_seule_{cut}.wav'])
    subprocess.run(['cp',f'tts/voix_{cut}.wav',f'../livrables/audio/voix_feminine_seule_{cut}.wav'])
    print(cut,'voix au-dessus de la musique :',round(20*np.log10(rv/rm),1),'dB')
