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
g = auto([(0,1),(10.2,.9),(10.26,1.2),(11.66,1.2),(11.7,0),(12.04,0),(12.1,1),(20.5,1),(20.62,1.3),(22.1,1.3),(22.2,0),(23.8,0),(23.95,.6),(28.2,.6),(28.3,.75),(32.36,.7),(32.44,0),(33,0),(33.1,.7),(37.98,.9),(38.08,1.4),(38.5,1.3),(38.6,.35),(40.85,.35),(40.95,1),(43.28,.9),(43.34,0),(43.9,0),(44.05,.9),(47,1),(47.55,0),(47.6,0)])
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
def rustle(at, a=-16, d=.3): [put(noise(d,1500,9000,9)*(.5+.5*np.sign(np.sin(2*np.pi*27*U(d)))),at+i*.07,a-i*2) for i in range(3)]
def skid(at, d=.5, a=-20): u = U(d); put(nz(np.sin(2*np.pi*np.cumsum(1150-250*u/d+60*np.sin(2*np.pi*31*u))/SR)+.5*bp(rng.normal(size=len(u)),900,3000))*np.minimum(1,(d-u)/.1),at,a)
def motor(at, d, f0, f1, a): u = U(d); ph = 2*np.pi*np.cumsum(f0+(f1-f0)*u/d)/SR; put(nz(sum(np.sin(ph*k)/k for k in range(1,9)))*np.minimum(1,u/.05)*np.minimum(1,(d-u)/.15),at,a)
def horn(at, d=.18, a=-17): u = U(d); put(nz(np.sign(np.sin(2*np.pi*392*u))+np.sign(np.sin(2*np.pi*494*u)))*np.minimum(1,(d-u)/.03),at,a)
def zap(at, a=-15): click(at,a); put(tone(2600,1500,.16,16),at,a-3)
# hook: bush explodes, flying tackle
rustle(0,-9); popp(.05,-14); whoosh(.9,-11,.5); thud(1.58,-2); put(noise(.3,300,4000,14),1.58,-9); rustle(1.62,-17); [thud(1.95+i*.28,-15) for i in range(3)]; zap(2.84,-13); zap(3.2,-14)
buzz(4.5,-19,.22); buzz(5.58,-19,.22); [bell(f,6.72+i*.07,-17,3,1.1) for i,f in enumerate((1046,1318,1568,2093))]; [click(4.0+i*.9,-24) for i in range(3)]
whoosh(7.56,-15); [thud(9.05+i*.35,-13) for i in range(3)]; thud(9.78,-6)
whoosh(10.22,-12,.3); thud(10.36,-7); whoosh(10.9,-15); u = U(.36); put(np.sin(2*np.pi*np.cumsum(500+2600*(u/.36)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.36,1000,8000)[:len(u)],11.7,-15)
motor(12.06,2.05,70,82,-30); horn(12.5,.1,-22); horn(12.64,.14,-22); put(tone(900,300,.25,8),13.44,-18)
rustle(14.25,-12); thud(14.36,-9); rustle(15.3,-16); rustle(16.3,-15); [click(15.0+i*.11,-26) for i in range(18)]; put(tone(300,520,.3,4),15.9,-21)
motor(17.28,1.4,75,75,-31); [zap(x,-10) for x in (17.76,18.14)]; click(18.46,-16)
motor(18.76,1.1,110,150,-24); zap(18.86,-10); zap(19.14,-10); skid(19.85,.55,-16); horn(20.3,.1,-21)
whoosh(20.58,-11,.35); [bell(f,20.66+i*.1,-17,3,1.2) for i,f in enumerate((523,659,784,1046))]; put(noise(1.4,120,700)*(.5+.4*np.sin(2*np.pi*4*U(1.4))),20.7,-29)
[put(noise(.1,2500,7000,30),22.3+i*.13,-32) for i in range(4)]; rustle(22.5,-18); siren(22.94,.85,-18); thud(23.24,-8)
put(bp(rng.normal(size=int(.35*SR)),300,1800),23.82,-31); thud(24.1,-9); whoosh(23.95,-14); zap(24.72,-20); zap(26.52,-20); thud(26.96,-6); whoosh(26.8,-16)
whoosh(28.3,-15); thud(28.72,-5); ching(28.75,-12)
thud(30.5,-10); thud(32.48,-2); put(noise(.12,500,3500,40),32.48,-8); bell(190,32.48,-17,3,.9)
[bell(2000+i*70,33.32+i*.1,-24,16,.2) for i in range(15)]; [put(noise(.1,2500,8000,25),33.3+i*.1,-28) for i in range(14)]; ching(34.88,-10); [put(tone(180,240,.04,30),34.95+i*.07,-27) for i in range(6)]
horn(35.5,.3,-19); [step(36.0+i*.33,-15) for i in range(6)]; [bell(f,38.06+i*.05,-14,3,1.2) for i,f in enumerate((784,988,1175,1568,1976))]; crowd(38.05,.9,-15); [popp(38.1+i*.09,-18) for i in range(4)]; thud(38.08,-9)
[put(noise(.05,1500,5000,60),38.7+i*.12,-25) for i in range(6)]; [put(tone(f,f*.94,.3,5),39.5+i*.3,-17) for i,f in enumerate((330,294,233))]; thud(39.26,-10)
motor(40.92,2.0,80,62,-29); horn(41.9,.09,-20); horn(42.03,.13,-20); whoosh(42.55,-16); thud(43.34,-3); put(noise(.14,900,6000,30),43.34,-6); ching(43.42,-15)
thud(44.76,-9); thud(45.72,-9); bell(660,46.42,-15,3,1.1); bell(990,46.5,-17,3,1.1); rustle(46.58,-15)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l4.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l4.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
