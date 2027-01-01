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
g = auto([(0,.9),(8.15,.9),(8.25,1.2),(9.45,1.2),(9.5,0),(9.82,0),(9.9,1),(16.9,1),(17.3,.6),(17.95,.6),(18.05,1.35),(20.4,1.3),(20.6,1),(24.4,1.1),(24.46,0),(25.9,0),(26.05,.6),(30.1,.6),(30.2,.75),(33.8,.7),(34.85,0),(35.4,0),(35.5,.7),(40.78,.6),(40.86,0),(41.5,0),(41.8,.6),(43.9,.6),(44,.9),(47,1),(47.55,0),(47.6,0)])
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
def wash(at, d, a): u = U(d); put(noise(d,120,5500)*np.minimum(1,u/(d*.35))*np.exp(-np.maximum(0,u-d*.35)*4/d),at,a)
def plop(at, a=-20): put(tone(520,1150,.07,22),at,a)
def quack(at, a=-20): u = U(.16); put(nz(bp(np.sign(np.sin(2*np.pi*np.cumsum(330-500*u)/SR)),500,2600))*np.exp(-u*9),at,a)
def rainbed(at, d, a=-33): u = U(d); put(noise(d,1400,9000)*np.minimum(1,u/.15)*np.minimum(1,(d-u)/.15),at,a)
rainbed(0,8.2); rainbed(9.86,22.9); rainbed(35.44,3.56); rainbed(41.72,5.9); [plop(rng.uniform(10,32),-27) for _ in range(26)]
# hook: the wave lands
wash(0,1.15,-7); splash(.5,-6,1.0); thud(.55,-4); crowd(.02,.5,-20); thud(1.02,-5); put(noise(.14,900,6000,30),1.03,-9); quack(1.9,-23)
buzz(2.66,-19,.22); buzz(3.74,-19,.22); plop(4.3,-15); [plop(4.6+i*.22,-21) for i in range(4)]; wash(4.7,.8,-21)
splash(5.58,-10); whoosh(5.56,-15); [thud(6.9+i*.33,-15) for i in range(2)]; thud(7.64,-6); plop(6.0,-18); quack(6.3,-24)
whoosh(8.2,-12,.3); thud(8.3,-7); whoosh(8.85,-15); u = U(.36); put(np.sin(2*np.pi*np.cumsum(500+2600*(u/.36)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.36,1000,8000)[:len(u)],9.5,-15)
[step(10.0+i*.45,-22) for i in range(4)]; popp(13.42,-12); popp(13.62,-14); popp(13.74,-14); [bell(f,14.16+i*.08,-19,3,1.1) for i,f in enumerate((523,659,784,1046))]; quack(13.0,-22); quack(15.1,-24)
motor(15.42,2.55,68,74,-31); [put(noise(.16,600,2600,12),15.5+i*.45,-27) for i in range(5)]; popp(17.35,-14); put(tone(180,420,.35,4),17.3,-20)
motor(17.95,.7,120,170,-22); wash(18.02,.8,-6); splash(18.1,-7); thud(18.06,-5); wash(18.66,.85,-4); thud(18.98,-3); crowd(18.66,.55,-15); splash(18.98,-5,1.0)
[splash(19.45+i*.24,-20,.2) for i in range(4)]; horn(19.4,.1,-24); [plop(20.55+i*.17,-19) for i in range(11)]; [splash(21.92+i*.16,-21,.14) for i in range(4)]; quack(22.3,-21)
motor(22.7,1.75,70,70,-32); crowd(24.3,.1,-40); siren(24.46,1.35,-17); thud(24.46,-8); thud(25.0,-14)
splash(25.95,-17); whoosh(27.0,-17); motor(26.95,1.9,210,230,-33); horn(27.9,.08,-25); thud(28.5,-5); whoosh(28.36,-16); quack(29.7,-25)
whoosh(30.18,-15); thud(31.05,-6); ching(31.08,-13); thud(31.95,-6); [click(31.97+i*.09,-17) for i in range(3)]
def knock(at, a=-3): thud(at,a); put(noise(.12,500,3500,40),at,a-6); bell(190,at,a-15,3,.7)
[knock(x,-9) for x in (33.87,34.32)]; knock(34.86,-2); [plop(33.0+i*.3,-22) for i in range(7)]
[step(35.6+i*.4,-20) for i in range(4)]; motor(36.7,.95,120,150,-22); wash(37.05,1.1,-6); splash(37.36,-5,1.0); thud(37.36,-5); siren(37.9,.95,-23); skid(38.1,.3,-25)
knock(39.2,-5); knock(40.86,-2); ching(39.3,-14); [click(40.95+i*.07,-17) for i in range(6)]
[plop(41.9+i*.3,-22) for i in range(6)]; [put(tone(f,f*.94,.28,5),42.7+i*.28,-19) for i,f in enumerate((330,294,233))]; thud(43.36,-8)
thud(44.84,-9); thud(45.76,-9); bell(660,46.47,-15,3,1.1); bell(990,46.55,-17,3,1.1); wash(46.35,.9,-20); quack(46.9,-22)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l5.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l5.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
