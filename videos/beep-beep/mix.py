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
g = auto([(0,.3),(.5,.6),(.6,.9),(8.75,.9),(8.85,1.2),(10.1,1.2),(10.16,0),(10.48,0),(10.55,1),(15.3,1),(15.6,.5),(16.5,.35),(16.6,0),(18.15,0),(18.25,1.2),(22.7,1.15),(25.2,1),(25.28,0),(26.35,0),(26.45,.6),(30.6,.6),(31.6,.6),(31.7,.9),(33,.9),(34.5,.7),(35.25,.7),(35.3,0),(36.3,0),(36.8,.8),(42.2,.8),(42.5,0),(43.5,0),(43.7,.5),(44.45,0),(45.0,0),(45.3,.9),(47.8,.9),(48.35,0),(48.4,0)])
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
def hoot(at, d, a=-7, f=(370,466)):
    """a proper car horn"""
    u = U(d); y = sum(np.sin(2*np.pi*q*h*u+h)*w for q in f for h,w in ((1,1),(2,.8),(3,.65),(4,.4),(5,.3),(6,.18),(7,.1))); y = np.tanh(nz(y)*2.2)*np.minimum(1,u/.012)*np.minimum(1,(d-u)/.04); put(bp(y,220,4500),at,a)
def toot(at, a=-12, d=.2): u = U(d); put(nz(bp(np.sign(np.sin(2*np.pi*np.cumsum(300+60*np.sin(np.pi*u/d))/SR)),250,2200))*np.minimum(1,u/.01)*np.minimum(1,(d-u)/.03),at,a)
def woof(at, a=-9): u = U(.17); put(nz(bp(np.sign(np.sin(2*np.pi*np.cumsum(330-1100*u+2600*u*u)/SR))+.7*rng.normal(size=len(u)),180,1700))*np.exp(-u*13)*np.minimum(1,u/.006),at,a)
def waah(at, d=.55, a=-13):
    u = U(d); f = 430+170*np.sin(np.pi*np.minimum(1,u/d*1.15))+12*np.sin(2*np.pi*7*u); ph = 2*np.pi*np.cumsum(f)/SR; y = sum(np.sin(ph*k)*w for k,w in ((1,.6),(2,1),(3,.8),(4,.4),(5,.25))); put(nz(y)*np.minimum(1,u/.05)*np.minimum(1,(d-u)/.12),at,a)
def meow(at, d=.5, a=-17): u = U(d); f = 520+420*np.sin(np.pi*u/d); ph = 2*np.pi*np.cumsum(f)/SR; put(nz(np.sin(ph)+.6*np.sin(2*ph)+.3*np.sin(3*ph))*np.sin(np.pi*u/d)**.6,at,a)
def knock(at, a=-3): thud(at,a); put(noise(.12,500,3500,40),at,a-6); bell(190,at,a-15,3,.7)
# hook: straight in on the horn
hoot(0,.48,-6); thud(0,-8); meow(.05,.42,-15); whoosh(.3,-15); thud(.5,-4); click(.52,-13); click(.6,-15); siren(.55,1.1,-31)
hoot(2.12,.46,-8); thud(2.14,-8)
buzz(3.5,-19,.22); buzz(5.0,-19,.22); popp(5.86,-12); toot(6.1,-19,.14); toot(6.3,-19,.14)
whoosh(6.62,-15); [thud(7.1+i*.3,-17) for i in range(2)]; hoot(7.82,.21,-8); thud(8.28,-6)
whoosh(8.78,-12,.3); thud(8.9,-7); whoosh(9.4,-15); u = U(.34); put(np.sin(2*np.pi*np.cumsum(500+2600*(u/.34)**2+400*np.sin(2*np.pi*22*u))/SR)*.5+.4*noise(.36,1000,8000)[:len(u)],10.16,-15)
motor(10.5,1.6,95,55,-27); skid(11.95,.25,-27); [click(10.6+i*.5,-25) for i in range(5)]; meow(12.45,.4,-25)
popp(13.07,-16); [put(tone(190,120,.06,40)+.4*noise(.06,300,2500,60),13.55+i*.19,-13) for i in range(3)]; popp(14.0,-16); [bell(f,14.1+i*.09,-23,8,.3) for i,f in enumerate((1318,1568,1318,1568))]; put(tone(420,170,.6,3),15.42,-20); put(tone(300,900,.5,1),16.05,-27)
# the big one
hoot(16.62,1.5,-5); thud(16.62,-4); thud(17.1,-12); meow(16.75,.7,-16); [thud(16.9+i*.19,-16) for i in range(6)]; glass(17.5,-14); glass(17.62,-16); whoosh(17.9,-15)
waah(18.24,.6,-15); waah(18.9,.55,-16); [splash(18.3+i*.25,-25,.2) for i in range(5)]
[woof(x,-9) for x in (19.55,19.85,20.15,20.45)]; whoosh(20.74,-10,.35); put(tone(180,900,.3,4),20.76,-15); thud(21.3,-10); [whoosh(21.5+i*.18,-19,.16) for i in range(6)]
[(click(x,-12),popp(x+.02,-17)) for x in (22.95,23.2,23.45,23.72,23.98)]; crowd(23.0,2.15,-28); thud(25.29,-5); siren(25.29,1.1,-16)
whoosh(26.4,-16); popp(28.0,-14); thud(28.5,-9); thud(30.1,-7); popp(30.72,-15); buzz(31.05,-18,.25); [bell(f,31.7+i*.04,-20,4,.8) for i,f in enumerate((784,988,1175))]; buzz(32.05,-18,.25)
motor(33.08,.95,140,110,-23); hoot(33.14,.2,-19); hoot(33.42,.2,-20); skid(33.75,.35,-21); ching(34.15,-17)
knock(35.3,-3); [step(36.9+i*.3,-22) for i in range(4)]; motor(37.5,1.7,110,70,-26); hoot(39.45,.3,-15,(415,523)); hoot(39.95,.38,-15,(415,523)); popp(40.76,-13); [put(noise(.05,2500,8000,30),41.0+i*.11,-27) for i in range(9)]
knock(42.62,-5); ching(42.7,-14); knock(44.5,-2)
thud(45.99,-9); thud(46.82,-9); whoosh(47.42,-16); toot(47.86,-8,.34)
# loudness: gentle limiter then to -14 LUFS
def lufs(x): sf.write('/tmp/l6.wav',x,SR,subtype='FLOAT'); r = subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/l6.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
for _ in range(3): out *= db(-14-lufs(out)); out = np.where(np.abs(out)>.7,np.sign(out)*(.7+.19*np.tanh((np.abs(out)-.7)/.19)),out)
print('LUFS',lufs(out),'peak',np.abs(out).max(),'voice over bed dB',round(rms(np.stack([vo,vo],1)[vo.__abs__()>.01])-rms((mus*(g*duck)[:,None])[np.abs(vo)>.01]),1)); sf.write(sys.argv[1],out,SR)
