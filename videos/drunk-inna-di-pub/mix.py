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
g = auto([(0,1),(7.4,1),(7.5,.0),(8.15,0),(8.2,1),(10.25,.9),(10.3,0),(11.45,0),(11.5,1.2),(12.66,1.2),(12.7,0),(13.1,.0),(13.15,.8),(19.25,.8),(19.35,0),(21.2,0),(21.4,.55),(23.95,.55),(24.02,0),(24.7,0),(24.75,.7),(28.4,.6),(28.5,0),(29.05,0),(29.1,.8),(35.55,.7),(35.65,0),(37.3,0),(37.4,1),(44,1),(44.95,0),(45,0)])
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
# hook: siren, hurried steps, hiccup
thud(0,-9); siren(0,3.0,-26); [step(i*.242,-14) for i in range(12)]; popp(.02,-14); hic(2.9,-17); [glass(x,-26) for x in (.7,1.9)]
crowd(3.06,7.1,-31); hic(4.45); put(noise(.25,1500,6000,10),5.3,-26); thud(5.55,-7); put(noise(.3,2000,9000,16),5.55,-14)
bell(660,7.54,-17,4,.7); hic(8.02,-17); thud(8.18,-10)
put(noise(1.2,60,200),10.24,-40); put(noise(.55,3500,9500)*np.sin(np.pi*U(.55)/.55)**.5,10.58,-19); [put(noise(.03,900,2600,120),x,-20) for x in (10.3,11.3)]
whoosh(11.5,-12,.3); thud(11.6,-7); whoosh(12.1,-15); u = U(.42); put(np.sin(2*np.pi*np.cumsum(500+2600*(u/.42)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.42,1000,8000)[:len(u)],12.68,-15)
crowd(13.1,6.2,-32); [step(13.15+i*.2,-19) for i in range(4)]; bell(1400,14.9,-15,5,.7)
[glass(15.44+i*.085,-15) for i in range(9)]; [bell([1046,1318,1568,2093][i%4],16.9+i*.11,-25,10,.25) for i in range(14)]; ching(18.72,-15); put(tone(900,1500,.07,8),18.95,-19)
put(noise(.5,120,500,6),19.34,-9); thud(19.36,-6); [step(19.5+i*.27,-9) for i in range(5)]; put(tone(75,70,1.6,1.2),19.4,-20); thud(20.85,-10)
thud(24.02,-3); put(noise(.12,500,3500,40),24.02,-9); bell(190,24.02,-17,3,.9)
put(noise(2.3,1200,7000),24.7,-38); [click(24.7+i*.083,-32) for i in range(27)]; bell(392,24.78,-16,2.5,1.2); hic(26.9,-20)
whoosh(27.3,-15); put(noise(.25,2500,8000,9),27.4,-20); thud(28.48,-8); ching(28.5,-10)
[step(29.1+i*.17,-16) for i in range(6)]; [bell(900,29.2+i*.3,-24,9,.3) for i in range(4)]; thud(30.55,-11); siren(30.5,1.5,-32); moo(31.7,.85,-14)
crowd(32.2,3.3,-33); [put(noise(.35,700,5000,3),32.4+i*.9,-28) for i in range(2)]; put(noise(.35,300,1500,2),34.45,-27); glass(34.95,-16); u = U(.35); put(np.sin(2*np.pi*np.cumsum(900-1800*u)/SR)*.6,35.5,-21); thud(35.66,-4); ching(36.0,-10); 
whoosh(37.35,-16); glass(37.6,-13); popp(38,-15); whoosh(39.0,-16); thud(39.62,-6); ching(39.66,-14)
crowd(40.88,4,-32); put(noise(.5,500,2500)*np.sin(np.pi*U(.5)/.5),41.0,-24); thud(41.7,-9); thud(42.72,-9); bell(660,43.32,-15,3,1.1); bell(990,43.4,-17,3,1.1); hic(44.3,-15)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l2.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l2.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
