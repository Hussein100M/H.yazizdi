"""Sound for the edit, built in code: low music bed + a pop per card/chip, a tick per counter step,
a whoosh when the sphere comes in, a light hit when the closing word lands. Same frames as the reference."""
import numpy as np, wave, sys
SR=48000; FPS=30; N=int(SR*243/FPS)+SR//2
rng=np.random.default_rng(3)
L=np.zeros(N); R=np.zeros(N)
def at(f): return int(f/FPS*SR)
def add(sig,f,pan=0.0,g=1.0):
    i=at(f); j=min(N,i+len(sig)); s=sig[:j-i]*g
    L[i:j]+=s*np.sqrt((1-pan)/2)*1.41; R[i:j]+=s*np.sqrt((1+pan)/2)*1.41
def env(n,a=0.002,d=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def pop(freq=900,dur=0.12):
    n=int(SR*dur); t=np.arange(n)/SR; f=freq*(1+1.6*np.exp(-t/0.012))
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.001,0.035)*0.55
def tick(freq=2600):
    n=int(SR*0.03); t=np.arange(n)/SR
    return (np.sin(2*np.pi*freq*t)+0.4*rng.standard_normal(n))*env(n,0.0005,0.006)*0.35
def noise_sweep(dur,f0,f1,peak=0.6,g=0.5):
    n=int(SR*dur); x=rng.standard_normal(n); out=np.zeros(n); y=0.0
    fc=np.geomspace(f0,f1,n); a=1-np.exp(-2*np.pi*fc/SR)
    for k in range(n): y+=a[k]*(x[k]-y); out[k]=y
    out=out-np.convolve(out,np.ones(40)/40,'same')*0.5
    t=np.linspace(0,1,n); e=np.where(t<peak,(t/peak)**2,((1-t)/(1-peak))**1.5)
    return out/np.abs(out).max()*e*g
def hit():
    n=int(SR*0.9); t=np.arange(n)/SR
    body=np.sin(2*np.pi*(55+90*np.exp(-t/0.05))*t)*np.exp(-t/0.25)*0.7
    air=rng.standard_normal(n)*np.exp(-t/0.06)*0.12
    bell=sum(np.sin(2*np.pi*f*t)*np.exp(-t/dd)*g for f,dd,g in ((660,0.5,0.12),(990,0.35,0.08),(1320,0.25,0.05)))
    return body+air+bell
def sparkle():
    n=int(SR*0.12); t=np.arange(n)/SR
    return np.sin(2*np.pi*(3200+800*rng.random())*t)*env(n,0.001,0.02)*0.12

# --- music bed: warm low pad (A minor 9) + soft sub pulse on every half second ---
t=np.arange(N)/SR
pad=sum(np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.2*t)*0.6)*g for f,g in ((55,0.35),(110,0.22),(164.8,0.12),(220,0.08),(246.9,0.05),(329.6,0.04)))
pad*=np.minimum(1,t/0.25)*np.minimum(1,(N/SR-t)/0.6)
pulse=np.zeros(N)
for f in range(0,243,15):
    i=at(f); n=int(SR*0.35); tt=np.arange(n)/SR
    k=np.sin(2*np.pi*(48+60*np.exp(-tt/0.03))*tt)*np.exp(-tt/0.12)*(0.55 if f%30==0 else 0.3)
    j=min(N,i+n); pulse[i:j]+=k[:j-i]
bed=(pad*0.32+pulse*0.5)
L+=bed; R+=bed

# --- events (frames match the reference's onsets) ---
add(pop(700),0,-0.1,0.6)                         # glass card
add(pop(1100),2,0.0,0.8)                         # pill
add(pop(950),3,-0.5,1.0)                         # number chip
for f in (6,12): add(pop(1500,0.08),f,0.2,0.35)  # lead-in words
add(hit()*0.5,15,0,0.7)                           # payoff word lands
add(noise_sweep(0.8,500,5000,0.7,0.35),33,-0.4)  # streak lifts off
add(noise_sweep(0.35,800,9000,0.6,0.6),56,0.3)   # blur dissolve
add(pop(800),61,0,0.9)                            # counter card
prev=24
KEYS=[(66,24),(69,18),(72,13),(75,9),(78,6),(81,4),(84,3),(87,2),(90,1),(93,0)]
def count(f):
    if f<=66: return 24
    if f>=93: return 0
    for (f0,v0),(f1,v1) in zip(KEYS,KEYS[1:]):
        if f<=f1: return round(v0+(v1-v0)*(f-f0)/(f1-f0))
for f in range(66,94):                            # a tick on each step of the counter
    v=count(f)
    if v!=prev:
        steps=prev-v
        for s in range(steps): add(tick(2400+v*30),f+s/max(1,steps),0.1,1.0)
        prev=v
for f in (69,72,75): add(pop(1500,0.08),f,0,0.3)
add(noise_sweep(1.1,150,7000,0.75,0.9),96,0)     # whoosh as the sphere comes in (peaks on f99)
add(hit()*0.35,99,0,0.6)
add(noise_sweep(0.4,2000,9000,0.4,0.2),104,0)    # ring
for f in range(111,124,2): add(sparkle(),f,(f%5-2)/3)   # dots
add(pop(1300,0.1),129,0,0.35); add(hit()*0.4,132,0,0.6)  # orange word
for f,p in ((144,-0.6),(147,0.6),(150,-0.7),(151,-0.2),(153,0.5)): add(pop(900+40*(f-144)),f,p,1.0)  # swarm cards
add(noise_sweep(0.3,1500,10000,0.3,0.7),159,0); add(hit()*0.3,161,0,0.5)  # burst
for i in range(12): add(pop(1400+60*i,0.07),164+(i%4)+i*0.08,(i%5-2)/2.5,0.45)
add(noise_sweep(0.4,900,8000,0.6,0.55),179,0)    # dissolve back to the footage
for f in (195,201): add(pop(1500,0.08),f,0.2,0.35)
add(hit(),204,0,1.0)                              # closing word
add(pop(1200),213,-0.3,0.8)                       # orange dot
add(pop(820),219,-0.5,1.0); add(sparkle()*3,221,-0.5)   # coin
out=np.stack([L,R],1); out/=np.abs(out).max()*1.05
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print("ok")
