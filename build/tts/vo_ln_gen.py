# Voix lingala, étapes hors montage (voir vo_ln.py). LN_DIR=<dossier de travail> ; modèles téléchargés à part, enregistrements jamais versionnés.
#   python3 vo_ln_gen.py vits <dossier du modèle VITS-OpenBible-Lingala>        → <LN_DIR>/<fragment>_vn.wav   (paquet coqui-tts)
#   python3 vo_ln_gen.py timbre <référence.wav> [phrase:graine …]               → <LN_DIR>/phrases_vc/*.wav    (paquet chatterbox-tts)
import glob, json, os, sys, torch
D = os.environ['LN_DIR']; HERE = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1] == 'vits':
    import numpy as np, soundfile as sf
    from TTS.utils.synthesizer import Synthesizer
    M = sys.argv[2]; s = Synthesizer(tts_checkpoint=f'{M}/model_last.pth', tts_config_path=f'{M}/config.json', tts_speakers_file=f'{M}/speakers.pth', use_cuda=False)
    m = s.tts_model; m.speaker_manager = None; m.length_scale = .68; m.inference_noise_scale = .5; m.inference_noise_scale_dp = .6   # le modèle publié n'a qu'une voix effective
    for k, t in json.load(open(f'{HERE}/vo_ln_fragments.json', encoding='utf8')).items():
        os.makedirs(os.path.dirname(f'{D}/{k}'), exist_ok=True); torch.manual_seed(3 if k == 'f/m8x' else 1)
        sf.write(f'{D}/{k}_vn.wav', np.array(s.tts(text=t, speaker_name=None, split_sentences=False), dtype='float32'), s.output_sample_rate); print(k)
else:
    import torchaudio as ta
    load = torch.load; torch.load = lambda *a, **k: load(*a, **{**k, 'map_location': 'cpu'})
    from chatterbox.vc import ChatterboxVC
    m = ChatterboxVC.from_pretrained('cpu'); m.set_target_voice(sys.argv[2]); os.makedirs(f'{D}/phrases_vc', exist_ok=True)
    G = {'main90_09': 6, 'tv30_04': 8, 'caps15_02': 7}   # graines retenues après transcription
    for j in sys.argv[3:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{D}/phrases/*.wav'))]:
        n, _, g = j.partition(':'); torch.manual_seed(int(g or G.get(n, 5))); ta.save(f'{D}/phrases_vc/{n}.wav', m.generate(f'{D}/phrases/{n}.wav'), m.sr); print(n)
