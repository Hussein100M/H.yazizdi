"""Data for framed.html: smoothed monitor corners (scaled to 1080x1920) + per-frame L/R RMS for the meters.
usage: python3 tools/framedata.py corners.json mix.wav framedata.json"""
import json, sys, wave, numpy as np
cj, wav, out = sys.argv[1:4]
c = np.array([v for k, v in sorted(json.load(open(cj)).items(), key=lambda t: int(t[0]))]) * 1.5
k = np.exp(-0.5 * (np.arange(-6, 7) / 2.2) ** 2); k /= k.sum()          # gaussian sigma 2.2, window 13
p = np.concatenate([np.repeat(c[:1], 6, 0), c, np.repeat(c[-1:], 6, 0)])
g = np.stack([sum(k[j] * p[i + j] for j in range(13)) for i in range(len(c))])
w = wave.open(wav); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768
spf = w.getframerate() // 30
rms = [np.sqrt((x[i * spf:(i + 1) * spf] ** 2).mean(0)).tolist() for i in range(len(c))]
json.dump({"corners": np.round(g, 2).tolist(), "rms": rms}, open(out, "w"))
