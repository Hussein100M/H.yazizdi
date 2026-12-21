import json, wave, sys
from piper import PiperVoice, SynthesisConfig
M='tts/vits-piper-ar_JO-kareem-medium/ar_JO-kareem-medium.onnx'
v=PiperVoice.load(M, config_path=M+'.json')
cfg=SynthesisConfig(length_scale=float(sys.argv[1]) if len(sys.argv)>1 else 1.08, noise_scale=0.6, noise_w_scale=0.8)
for s in json.load(open('vo.json')):
    with wave.open('audio/%s.wav'%s['id'],'wb') as w: v.synthesize_wav(s['tts'], w, syn_config=cfg)
    with wave.open('audio/%s.wav'%s['id']) as w: print(s['id'], round(w.getnframes()/w.getframerate(),2))
