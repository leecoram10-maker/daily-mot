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
g = auto([(0,1),(28.55,1),(28.6,0),(29.25,0),(29.3,1.2),(30.25,1.2),(30.3,0),(31.1,0),(31.3,.6),(35.3,.6),(35.4,.35),(40.3,.5),(40.4,1.1),(41.7,.9),(41.9,.6),(49.55,.5),(49.6,0),(51.75,0),(51.85,.8),(60.3,.8),(60.45,1),(63.2,1),(63.35,.9),(66,1),(66.95,.0),(67,0)])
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
water, clang = load('water.mp3'), load('clang.mp3')
water *= db(-27-rms(water)); clang = nz(clang)*db(-9); on = np.argmax(np.abs(clang).max(1) > .25*np.abs(clang).max())/SR
# hook: splashing, siren
splash(0,-7,1.1); [splash(x,-14,.5) for x in (.55,1.0,1.5,1.95)]; put(water[:int(2.5*SR)],0,4); u = U(2.5); put(np.sin(2*np.pi*np.cumsum(700+350*np.sin(2*np.pi*1.6*u))/SR)*np.linspace(1,.2,len(u)),0,-27); popp(.02,-12)
put(water[:int(2.8*SR)],2.52,-3); popp(4.84)
z = U(.85); k = noise(.85,1500,8000)*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(38+70*z/.85)/SR)))*(.5+.5*z/.85); put(k,6.87,-17); put(clang[int(on*SR):int((on+.35)*SR)],8.05,-5); bell(3300,8.07,-20,12,.4)
put(tone(330,110,.7,2.5),9.9,-20)
for i in range(22): click(13.3+i*.058,-20)
ching(13.3,-9); [bell(rng.uniform(1900,3600),14.3+i*.07,-22,10,.4) for i in range(20)]; ching(15.04,-11)
for i in range(8): click(16.0+i*.14,-15)
buzz(16.84,-17,.35)
for i in range(6): put(noise(.03,900,2600,120),18.2+i*.33,-15 if i%2 else -12)
popp(19.35)
whoosh(20.5); [(whoosh(x-.28,-18,.3),thud(x,-6)) for x in (22.0,22.92,23.92)]; splash(22.05,-12); [ching(x,-17) for x in (22.1,23.02,24.02)]
put(noise(1.72,900,6500),24.84,-31); popp(24.9); put(tone(700,420,.16,8),25.9,-21); put(tone(680,400,.16,8),26.1,-21)
put(water[:int(2.6*SR)],26.56,-4); splash(28.48,-8); put(tone(160,520,.3,5),28.46,-16)
whoosh(29.26,-12,.3); thud(29.34,-7); whoosh(29.85,-15); u = U(.74); r = np.sin(2*np.pi*np.cumsum(500+2600*(u/.74)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.74,1000,8000)[:len(u)]; put(r,30.28,-15); thud(31.02,-10)
[put(np.sin(2*np.pi*4300*U(.28))*(np.sin(2*np.pi*26*U(.28))>0),31.1+i*.62,-37) for i in range(7)]; [click(33.25+i*.06,-20) for i in range(32)]; popp(32.4,-18); bell(1500,35.2,-19)
for i in range(3): u = U(.48); put((np.sin(2*np.pi*1050*u)+np.sin(2*np.pi*1320*u))*.5*(np.sin(2*np.pi*20*u)>0),35.46+i*.74,-19)
popp(37.95); [click(39.3+i*.062,-16) for i in range(12)]; bell(1300,40.1,-17)
whoosh(40.34,-13); thud(40.45,-9); thud(46.05,-5); bell(190,46.05,-17,3,.9)
whoosh(49.3,-16,.35); put(clang[int(on*SR):],49.63,1); thud(49.63,-5); thud(50.4,-4); put(tone(70,45,1.1,2.5),50.4,-12)
bell(880,51.88,-16); bell(1174,52.02,-16); whoosh(53.65,-17); buzz(54.28,-23,.18); popp(54.28)
put(tone(90,85,.22,6)*np.sign(np.sin(2*np.pi*34*U(.22))),56.95,-17); bell(2400,57.7,-19); whoosh(56.9,-18)
for x in (59.16,59.84): thud(x,-4); put(noise(.12,500,3500,40),x,-9)
[put(np.sin(2*np.pi*1000*U(.22)),60.6+i*.55,-33) for i in range(5)]; put(noise(2.7,90,320),60.45,-29)
put(water,63.3,-4); popp(63.32); thud(64.14,-9); thud(65.14,-9); bell(660,65.72,-15,3,1.1); bell(990,65.8,-17,3,1.1)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
