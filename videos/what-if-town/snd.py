# Sound kit for the series: everything is synthesised, no samples and no credits.
import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt
SR=48000;r=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:r.standard_normal(int(d*SR))
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos') if a and b else butter(o,a or b,'high' if a else 'low',fs=SR,output='sos'),x)
class Mix:
    def __init__(s,D):s.D=D;s.N=int(SR*D);s.t=np.arange(s.N)/SR;s.m=np.zeros((s.N,2))
    def env(s,*k):return np.interp(s.t,[a for a,_ in k],[b for _,b in k])
    def add(s,x,at,g=1,pan=0):
        i=int(at*SR);
        if i<0:x=x[-i:];i=0
        j=min(s.N,i+len(x));s.m[i:j,0]+=x[:max(0,j-i)]*g*min(1,1-pan);s.m[i:j,1]+=x[:max(0,j-i)]*g*min(1,1+pan)
    def bed(s,x,g=1,w=None):s.m[:,0]+=x*g;s.m[:,1]+=(x if w is None else w)*g
    def out(s,name):
        m=s.m;k=int(.1*SR);m[-k:]*=np.linspace(1,0,k)[:,None];m[:240]*=np.linspace(0,1,240)[:,None];m=np.tanh(m*1.5)/1.5;sf.write('m0.wav',m,SR,subtype='FLOAT')
        L=lambda f:subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
        I=float(L('m0.wav').split('I:')[-1].split('LUFS')[0]);g=-13.9-I
        subprocess.run(['ffmpeg','-v','error','-y','-i','m0.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=false','-ar','48000',name],check=True)
        o=L(name);print(name,o.split('I:')[-1].split('LUFS')[0].strip(),'LUFS peak',o.split('Peak:')[-1].split('dBFS')[0].strip());y=m*10**(g/20);print([round(float(20*np.log10(np.sqrt((y[i:i+2*SR]**2).mean())+1e-9))) for i in range(0,s.N,2*SR)])
hz=lambda m:440*2**((m-69)/12)
def box_(m,d=1.6,dt=1):x=T(d);f=hz(m)*dt;return (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*3.0*x)*np.exp(-x*9)+.18*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*16))*np.exp(-x*3.4)*np.minimum(1,x/.002)
def boom(d,f0,f1,k=5):x=T(d);return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*14))/SR)*np.exp(-x*k)
def metal(d,s,lo=180,hi=3800):q=np.random.default_rng(s);x=T(d);return sum(np.sin(2*np.pi*f*x+q.random()*6)*np.exp(-x*q.uniform(3,11)) for f in q.uniform(lo,hi,26))/8
def creak(d,f,s):x=T(d);p=np.cumsum(f*(1+.25*np.sin(2*np.pi*1.3*x+s)+.03*np.interp(x,np.linspace(0,d,40),np.random.default_rng(s).standard_normal(40))))/SR;return bp(np.sign(np.sin(2*np.pi*p))*(.4+.6*np.abs(np.sin(2*np.pi*7*x))),300,2200)*np.sin(np.pi*x/d)
def whoosh(d,lo,hi):x=T(d);return bp(nz(d),lo,hi)*np.sin(np.pi*x/d)**2
def bird(s,f=3200):
    q=np.random.default_rng(s);o=np.zeros(int(.9*SR))
    for i in range(q.integers(2,5)):x=T(.09);c=np.sin(2*np.pi*np.cumsum(f*q.uniform(.85,1.2)+900*np.sin(np.pi*x/.09))/SR)*np.sin(np.pi*x/.09);k=int((i*.15+q.random()*.03)*SR);o[k:k+len(c)]+=c
    return o
def caw(d=.38,f=560):x=T(d);p=np.cumsum(f*(1-.25*x/d)*(1+.03*np.sin(2*np.pi*60*x)))/SR;return bp((2*(p%1)-1)*(.7+.3*np.sin(2*np.pi*85*x))+nz(d)*.25,700,3600)*np.sin(np.pi*x/d)**.6
def crowd(d,s):  # soft garden chatter
    q=np.random.default_rng(s);o=np.zeros(int(d*SR))
    for _ in range(int(d*7)):
        l=q.uniform(.12,.3);x=T(l);f=q.uniform(180,420);v=sum(np.sin(2*np.pi*f*k*x*(1+.04*np.sin(2*np.pi*q.uniform(2,5)*x)))/k for k in(1,2,3,4));i=int(q.random()*(d-l)*SR);o[i:i+len(x)]+=v*np.sin(np.pi*x/l)*q.uniform(.3,1)
    return bp(o,300,1800)
