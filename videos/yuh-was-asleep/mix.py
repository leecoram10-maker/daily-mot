"""python mix.py OUT.wav : voice + ducked music + sound effects, about -14 LUFS"""
import subprocess, sys, numpy as np, soundfile as sf, os
from timing import DUR, LINES
from scipy.signal import butter, sosfilt
SR = 44100; N = int(DUR*SR); A = os.path.dirname(os.path.abspath(__file__))+'/audio/'; rng = np.random.default_rng(3); db = lambda d: 10**(d/20)
def load(f):
    b = subprocess.run(['ffmpeg','-v','error','-i',A+f,'-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout; return np.frombuffer(b,'f4').reshape(-1,2).copy()
rms = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
raw = load('vo.mp3').mean(1); v = raw.copy(); ref = rms(raw[np.abs(raw)>.01])
for L in LINES:
    a, b = int(max(0,L[0][1]-.05)*SR), int((L[-1][2]+.05)*SR); b = min(b,len(v)); d = np.clip((ref-rms(raw[a:b]))*.55,-4,6); n = int(.02*SR); g = np.full(b-a,db(d)); g[:n] = np.linspace(1,db(d),n); g[-n:] = np.linspace(db(d),1,n); v[a:b] *= g
vo = np.zeros(N); v = v[:N]; vo[:len(v)] = v*db(-17-rms(v[np.abs(v)>.01])); out = np.stack([vo,vo],1)
t = np.arange(N)/SR; auto = lambda p: np.interp(t,[a for a,_ in p],[b for _,b in p])
mus = np.zeros((N,2)); m = load('music.mp3')[:N]; mus[:len(m)] = m; mus *= db(-19-rms(m))
g = auto([(0,1),(6.2,1),(6.3,.0),(7.55,0),(7.6,1),(10.8,.9),(10.86,1.2),(12.28,1.2),(12.32,0),(12.7,0),(12.76,.9),(23.45,.8),(23.55,0),(26.0,0),(26.2,.55),(30.2,.55),(30.28,0),(30.9,0),(31,.7),(35.7,.6),(35.82,0),(36.4,0),(36.55,.6),(40.1,.6),(40.2,0),(42.8,0),(42.9,1),(49.8,1),(50.7,0),(50.8,0)])
env = np.convolve(np.abs(vo),np.ones(4410)/4410,'same'); duck = np.convolve(1-.68*np.clip(env/.05,0,1),np.ones(6615)/6615,'same'); out += mus*(g*duck)[:,None]
def put(x, at, gain=0, pan=0):
    x = np.stack([x,x],1) if x.ndim == 1 else x; i = int(at*SR); x = x[:max(0,N-i)]*db(gain); k = min(400,len(x)); x = x.copy(); x[-k:] *= np.linspace(1,0,k)[:,None]; out[i:i+len(x)] += x*[1-max(0,pan),1+min(0,pan)]
U = lambda d: np.arange(int(d*SR))/SR; nz = lambda x: x/(np.abs(x).max()+1e-9)
def bp(x, lo, hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def tone(f0, f1, d, dec): u = U(d); y = np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*u/d)/SR)*np.exp(-u*dec); y[:60] *= np.linspace(0,1,60); return y
def noise(d, lo, hi, dec=0): return nz(bp(rng.normal(size=int(d*SR)),lo,hi)*np.exp(-U(d)*dec))
def thud(at, a=-7): put(tone(120,38,.35,9)+.35*noise(.35,80,900,22),at,a)
def whoosh(at, a=-17, d=.25): u = U(d); put(noise(d,400,5000)*np.sin(np.pi*u/d)**2,at,a)
def bell(f, at, a, dec=4, d=1): u = U(d); put(nz(sum(w*np.sin(2*np.pi*f*h*u)*np.exp(-u*dec*(1+.6*i)) for i,(h,w) in enumerate(((1,1),(2.0,.45),(3.01,.2),(4.1,.1))))),at,a)
def ching(at, a=-12): bell(2100,at,a,7,.6); bell(2800,at+.09,a,5,.8)
def click(at, a=-22): put(noise(.02,1500,7000,160),at,a)
def popp(at, a=-14): put(tone(380,950,.09,26),at,a)
def splash(at, a=-9, d=.9): put(noise(d,500,7000,5)+.5*noise(d,150,900,7),at,a)
def buzz(at, a=-15, d=.3): u = U(d); put(np.sign(np.sin(2*np.pi*140*u))*.6,at,a)
def glass(at, a=-18): bell(rng.uniform(2300,3100),at,a,11,.4)
def crowd(at, d, a): u = U(d); y = sum(bp(rng.normal(size=len(u)),f,f*1.5)*(.6+.4*np.sin(2*np.pi*rng.uniform(1.5,4)*u+rng.uniform(0,6))) for f in (180,260,380,520,760)); y = nz(y)*np.minimum(1,u/.1)*np.minimum(1,(d-u)/.1); put(y,at,a)
def siren(at, d, a): u = U(d); put(np.sin(2*np.pi*np.cumsum(700+350*np.sin(2*np.pi*1.6*u))/SR)*np.minimum(1,(d-u)/.2),at,a)
def hic(at, a=-15): put(tone(300,760,.07,10),at,a); put(tone(760,420,.05,20),at+.06,a-4)
def step(at, a=-15): put(tone(95,50,.12,25)+.3*noise(.12,200,1200,45),at,a)
def moo(at, d=.95, a=-11):
    u = U(d); f = 150+55*np.sin(np.pi*np.minimum(1,u/d*1.25))-35*(u/d); ph = 2*np.pi*np.cumsum(f)/SR; y = sum(np.sin(ph*k)/k**.8 for k in range(1,14)); y = bp(y,140,900)+.5*bp(y,900,1500)*(u/d); put(nz(y)*np.minimum(1,u/.12)*np.minimum(1,(d-u)/.25),at,a)
def snr(at, d=.75, a=-20): u = U(d); y = bp(rng.normal(size=len(u)),180,1100)*(.5+.5*np.sign(np.sin(2*np.pi*(34+10*u/d)*u)))*np.sin(np.pi*u/d)**1.3; put(nz(y),at,a); put(tone(900,1500,.28,3)*np.hanning(int(.28*SR)),at+d+.1,a-12)
def knk(at, a=-5): put(tone(210,150,.08,40)+.6*noise(.08,400,2500,70),at,a); put(tone(95,70,.12,22),at,a-3)
# hook: siren, scuffle, a snore
thud(0,-9); siren(0,3.1,-26); [step(i*.48,-15) for i in range(6)]; [put(noise(.22,900,5000,9),.2+i*.48,-27) for i in range(6)]; snr(.1,.8,-21); snr(1.6,.8,-21); popp(.02,-14); thud(2.36,-8)
popp(3.14,-14); [put(noise(.25,700,3000)*np.hanning(int(.25*SR)),3.3+i*.7,-31) for i in range(4)]; click(4.9,-14); put(tone(190,60,.5,5),4.9,-21); snr(4.9,.9,-25)
snr(6.3,.45,-19); snr(7.0,.5,-17)
put(noise(1.5,90,420),7.65,-27); bell(2450,9.22,-11,6,.7); put(tone(140,80,.12,25),9.22,-13); [bell(1800,9.5+i*.13,-26,12,.2) for i in range(3)]; thud(10.32,-10)
whoosh(10.84,-12,.3); thud(10.96,-7); whoosh(11.5,-15); u = U(.4); put(np.sin(2*np.pi*np.cumsum(500+2600*(u/.4)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.4,1000,8000)[:len(u)],12.32,-15)
crowd(12.72,2.9,-28); u = U(.5); put(nz(np.sign(np.sin(2*np.pi*np.cumsum(420+120*np.sin(np.pi*u/.5))/SR))*np.sin(np.pi*u/.5)),12.85,-27); [glass(13.62+i*.12,-15) for i in range(12)]; [put(tone(260+40*i,180,.1,18),13.8+i*.24,-19) for i in range(6)]
[bell(f,16.24+i*.07,-18,3,1.2) for i,f in enumerate((1046,1318,1568,2093))]; [bell(3200+rng.uniform(-300,400),17.3+i*.16,-29,16,.2) for i in range(6)]; popp(17.8,-15); put(noise(.2,600,3500,12),18.3,-19); ching(18.5,-20)
[step(18.95+i*.2,-17) for i in range(3)]; put(noise(.35,200,1500,8),20.75,-13); thud(20.95,-10); put(tone(520,240,.3,7),20.8,-20); snr(22.35,.8,-15)
put(noise(2.5,80,260),23.55,-36); snr(23.6,.6,-18); [knk(x,-4) for x in (24.44,24.92,25.36)]; click(24.05,-14); put(tone(300,900,.14,10),25.64,-16)
u = U(.5); put(bp(rng.normal(size=len(u)),300,1800)*np.linspace(.2,1,len(u)),26.0,-31); thud(26.12,-7); whoosh(26.2,-13); [whoosh(27.45+i*.24,-25,.16) for i in range(4)]; thud(30.28,-3); put(noise(.12,500,3500,40),30.28,-9); bell(190,30.28,-17,3,.9)
whoosh(30.86,-16); thud(31.12,-4); put(noise(.1,300,2500,35),31.12,-10); whoosh(32.62,-15); ching(33.0,-11); thud(33.04,-10)
snr(34.75,.7,-20); thud(35.82,-4); [bell(f,35.82,a_,3.5,1.1) for f,a_ in ((311,-10),(523,-15),(887,-18))]; put(noise(.25,700,5000,14),35.82,-13)
popp(37.66,-15); [whoosh(38.7+i*.28,-26,.18) for i in range(4)]; 
put(np.sign(np.sin(2*np.pi*55*U(1.1)))*np.linspace(0,.5,int(1.1*SR)),40.3,-34); [click(40.3+i*.25,-22) for i in range(5)]; popp(41.5,-10); put(noise(.18,800,4000,14),41.45,-18); ching(41.82,-7); [bell(f,41.86+i*.06,-16,3,1) for i,f in enumerate((1318,1568,2093,2637))]
whoosh(43.0,-16); thud(43.4,-9); whoosh(44.95,-16); thud(45.34,-7); thud(46.2,-10)
snr(46.95,.6,-22); thud(47.68,-9); thud(48.64,-9); bell(660,49.27,-15,3,1.1); bell(990,49.35,-17,3,1.1); snr(49.7,.75,-14)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l3.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l3.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
