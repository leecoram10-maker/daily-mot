# Every sound is made here from the same simulation as the picture. The whole 63 s is worked out as a circle.
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=63;n=SR*T;Z=np.load('sim.npz');TL=json.load(open('timeline.json'));rg=np.random.default_rng(5)
ST=61.4 # engine is off here: start working from this moment so the join at 0 is mid-flow
t=(np.arange(n)/SR+ST)%T
I=lambda k:np.interp(t,Z['t'],Z[k])
def filt(x,lo=None,hi=None,o=2):
    w=np.concatenate([x[-SR:],x]) # run in from the end, so it stays a circle
    if lo:w=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),w)
    if hi:w=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),w)
    return w[SR:]
def smooth(x,ms):
    k=int(SR*ms/1000);k=np.hanning(k*2+1);k/=k.sum();m=len(k)//2;return fftconvolve(np.concatenate([x[-m:],x,x[:m]]),k,'valid')
noise=rg.standard_normal(n)
def engine(f,load,formants,nh,rough,seed):
    r=np.random.default_rng(seed);jit=np.interp(np.arange(n),np.arange(0,n,SR//40),r.standard_normal(len(range(0,n,SR//40))))
    ph=np.cumsum(f*(1+rough*jit))/SR;ph*=2*round(ph[-1]/2)/ph[-1];o=np.zeros(n)
    for k in range(1,nh+1):
        fr=k*f/2;amp=sum(g*np.exp(-((fr-c)/w)**2) for c,w,g in formants)+.5/k
        amp*=(1 if k%2==0 else .42)*(1/(1+np.exp((fr-(900+2600*load))/260)))*(fr<9000)
        o+=amp*np.sin(2*np.pi*k*ph/2+r.random()*6.28)
    puls=(.5+.5*np.cos(2*np.pi*ph))**3;return o,puls
g=smooth(I('g'),18);c=smooth(I('c'),14);v=I('v');rpm=smooth(I('rpm'),10);cor=smooth(I('cor'),40)
load=np.clip(g*(1-.3*c)+.04,0,1);f=np.maximum(rpm,300)/30*1.32
e,p=engine(f,load,[(170,70,1.),(430,130,1.25),(860,230,.95),(1600,420,.45)],36,.012,1)
lvl=.2+.2*np.clip(rpm/6000,0,1)+.75*load
eng=np.tanh(e*(.35+.85*load))*lvl+filt(noise,300,3800)*p*(.05+.24*load)*np.clip(rpm/3500,.3,1.2)
out=eng*.66;side=np.zeros(n)
seg=np.clip(-np.gradient(smooth(I('g'),40))*SR*.1,0,1);bur=smooth(seg,60);out+=filt(noise*(rg.random(n)<.014)*14,90,1500)*bur*np.clip((rpm-2500)/2500,0,1)*.6
# one-shots, wrapped round the circle
def put(at,x,a=1,pn=0):
    i=(int(round(((at-ST)%T)*SR))+np.arange(len(x)))%n;np.add.at(out,i,x*a);np.add.at(side,i,x*a*pn)
E=lambda d:np.arange(int(d*SR))/SR
def nz(d,lo,hi,seed=0):x=np.random.default_rng(seed).standard_normal(int(d*SR));return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def clunk(fq,d=.09,s=0):x=E(d);return np.sin(2*np.pi*fq*x*(1+.6*np.exp(-x*60)))*np.exp(-x*45)+nz(d,500,4500,s)*np.exp(-x*110)*1.1
for i,(a0,b0) in enumerate(TL['C']):put(a0,clunk(150,s=i),.72,.3);put(b0,clunk(210,s=i+50),.4,.3)
for i,(a0,b0) in enumerate(TL['B']):put(a0,clunk(120,s=i+100),.45,-.1);put(b0,clunk(180,s=i+150),.25,-.1)
for i,(a0,b0) in enumerate(TL['A']):put(a0,clunk(260,.06,i+200),.26,-.3)
def shift(s):x=E(.16);return nz(.16,900,6000,s)*(np.exp(-((x-.02)/.008)**2)+1.3*np.exp(-((x-.1)/.01)**2))+np.sin(2*np.pi*320*x)*np.exp(-((x-.1)/.02)**2)*.6
GE=[x for x in TL['GE'][1:]]
for i,(a0,k) in enumerate(GE):put(a0-.09,shift(i),.42)
for i,(a0,b0) in enumerate(TL['C']):
    if 3<a0<57 and i%2==0:x=E(.12);put(a0+.04,nz(.12,150,2400,i+7)*np.exp(-x*42),.75)
TC=TL['TC'];sg=TL['sg']
# tyres: every bend, the launch, the stop
kq,kv=[0,2.95,3.0,4.0,4.4],[0,0,.7,.45,0]
for q in TC:kq+=[q-.62,q-.4,q+.35,q+.8];kv+=[0,.8,.95,0]
kq+=[57.3,57.45,58.15,58.32,63];kv+=[0,1.2,1.2,0,0]
sq=np.interp(t,kq,kv);w=1+.05*np.sin(2*np.pi*1.7*t)+.02*np.interp(np.arange(n),np.arange(0,n,2400),rg.standard_normal(len(range(0,n,2400))))
base=np.interp(t,sum([[q-.6,q,q+.8] for q in TC],[0])+[57.3,58.3],sum([[930+(i%3)*50,800+(i%3)*50,700] for i,q in enumerate(TC)],[800])+[1100,820])+90*g
q=np.cumsum(smooth(base,40)*w)/SR;ty=np.tanh(1.6*np.sin(2*np.pi*q)+.7*np.sin(2*np.pi*q*1.503)+.5*np.sin(2*np.pi*q*2.02))*.5+filt(noise,700,2600)*.8
out+=ty*smooth(sq,30)*.36
out+=filt(np.roll(noise,9999),80,700)*(v/75)**1.3*.26+filt(np.roll(noise,77777),900,5000)*(v/75)**2.2*.12
# sirens: louder when one is about to come past
sn=np.interp(t,[0,2.2,3.6,8,12,20,30,42,55,56.6,57.8,63],[0,0,.35,.5,.45,.55,.62,.7,.75,.5,0,0])
for q in [1,5,8,11,13,16]:sn=np.maximum(sn,1.5*np.interp(t,[TC[q]-1.9,TC[q]-.95,TC[q]-.42,TC[q]-.36],[0,1,1,0]))
yelp=(np.floor(t/4)%2==1);fm=np.where(yelp,950+330*np.sin(2*np.pi*3.2*t),900+330*np.sin(2*np.pi*.42*t));ph=np.cumsum(smooth(fm,30))/SR
si=np.sin(2*np.pi*ph)+.45*np.sin(4*np.pi*ph)+.2*np.sin(6*np.pi*ph);ph2=np.cumsum(smooth(760+260*np.sign(np.sin(2*np.pi*1.1*t)),20))/SR;si2=np.sin(2*np.pi*ph2)+.4*np.sin(4*np.pi*ph2)
sn=smooth(sn,60);out+=filt(si,300,2600)*sn*.088+filt(si2,300,2400)*sn*.046;side+=filt(si,300,2600)*sn*.03*np.sin(2*np.pi*t/9)
# a police car through a shop window
def crash(s):
    x=E(1.1);o=np.sin(2*np.pi*(48+70*np.exp(-x*22))*x)*np.exp(-x*9)*1.5+nz(1.1,120,2600,s)*np.exp(-x*13)*1.5+nz(1.1,2500,9000,s+1)*np.exp(-x*7)*.55;r=np.random.default_rng(s)
    for _ in range(26):
        d=.04+r.random()**1.6*.8;i=int(d*SR);y=E(.12);z=np.sin(2*np.pi*(2300+r.random()*4200)*y)*np.exp(-y*(35+40*r.random()))*.28*(1-d);m=min(len(z),len(o)-i);o[i:i+m]+=z[:m]
    return o*np.minimum(1,(1.1-x)*8)
for i,q in enumerate([1,5,8,11,13,16]):put(TC[q]-.42,crash(i+400),.95,.25*(1 if sg[q]>0 else -1));put(TC[q]-.36+.0,np.sin(2*np.pi*np.cumsum(900*np.exp(-E(.7)*2.2))/SR)*np.exp(-E(.7)*3),.09)
# things you drive through
def smash(k,s):
    x=E(.35);r=np.random.default_rng(s);o=np.zeros(len(x))
    if k=='box':o=nz(.35,180,1500,s)*np.exp(-x*22)*1.2+np.sin(2*np.pi*150*x)*np.exp(-x*30)*.7
    elif k=='bin':o=(np.sin(2*np.pi*410*x)+np.sin(2*np.pi*633*x)+.7*np.sin(2*np.pi*1187*x))*np.exp(-x*14)*.45+nz(.35,300,4000,s)*np.exp(-x*30)
    elif k=='cone':o=np.sin(2*np.pi*(210-120*x)*x)*np.exp(-x*22)*.9+nz(.35,300,1800,s)*np.exp(-x*45)*.6
    else:
        for j in range(7):
            i=int((.015+.03*j+.015*r.random())*SR);y=x[:len(x)-i];o[i:]+=(np.sin(2*np.pi*(120+90*r.random())*y)*np.exp(-y*40)+nz(.35,200,1400,s+j)[:len(y)]*np.exp(-y*60)*.8)*.5
    return o
for i,(a0,k) in enumerate([[14.45,'box'],[15.0,'bin'],[16.7,'box'],[17.35,'bin'],[22.65,'fruit'],[23.35,'box'],[24.0,'fruit'],[25.75,'fruit'],[26.35,'fruit'],[29.2,'box'],[41.2,'cone'],[43.95,'box'],[46.4,'cone'],[48.95,'bin'],[51.45,'cone'],[53.95,'fruit']]):put(a0,smash(k,i+600),1.0)
# horns from the cars coming at you, dropping as they go by
for i,q in enumerate(TL['TR']):x=E(1.0);d=1-.16/(1+np.exp(-(x-.62)*16));ph=np.cumsum(d)/SR;f0=[392,440,349,466,415][i];z=(np.sign(np.sin(2*np.pi*f0*ph))+np.sign(np.sin(2*np.pi*f0*1.26*ph)))*.5*np.interp(x,[0,.03,.62,1],[0,.5,1,0]);put(q['t']-.62,sosfilt(butter(2,2600,'low',fs=SR,output='sos'),z),.17,np.sign(q['l'])*.7);y=E(.5);put(q['t']-.25,nz(.5,250,2200,i+800)*np.sin(np.pi*y/.5)**2,.55,np.sign(q['l'])*.7)
def beep(fq,d):x=E(d);return (np.sin(2*np.pi*fq*x)+.3*np.sin(4*np.pi*fq*x))*np.minimum(1,x*200)*np.minimum(1,(d-x)*60)
for a0 in(1,1.65,2.3):put(a0,beep(660,.12),.3)
put(3,beep(1320,.36),.34)
for i,a0 in enumerate([2.6,12,22,30.2,42]):put(a0,beep(990,.06),.16);put(a0+.07,beep(1320,.1),.16)
# bank alarm: rings until you are out of earshot
al=np.interp(t,[0,3.2,6.5,62.3,62.45,63],[1,1,0,0,1,1]);bell=(np.sin(2*np.pi*1870*t)+.7*np.sin(2*np.pi*2610*t)+.4*np.sin(2*np.pi*3390*t))*np.exp(-((t*11)%1)*4.5);out+=bell*al*.075;side-=bell*al*.03
# lads: running feet, doors
def step(s):x=E(.07);return np.sin(2*np.pi*130*x)*np.exp(-x*70)+nz(.07,400,3000,s)*np.exp(-x*90)*.7
for k in range(3):
    for a0,b0 in((.05+k*.26,1.45+k*.4),(58.75+k*.16,59.35+k*.16),(61.25+k*.09,62.6+k*.12)):
        for j,x0 in enumerate(np.arange(a0,b0,np.pi/17)):put(x0,step(j+k*9),.3,-.3)
for a0 in(1.45,1.85,2.25,58.75,58.95,59.1):x=E(.16);put(a0,np.sin(2*np.pi*88*x)*np.exp(-x*30)*1.2+nz(.16,200,2500,int(a0*9))*np.exp(-x*55),.8)
for i,a0 in enumerate([59.95,60.1,60.95]):put(a0,beep([330,300,520][i],[.1,.16,.12][i]),.2)
L=out+side;R=out-side;X=np.stack([L,R],1);X=np.stack([filt(X[:,i],35) for i in(0,1)],1)
X=np.roll(X,int(ST*SR),0);X/=np.sqrt((X**2).mean());
env=np.sqrt(smooth((X**2).mean(1),180));X/=(env[:,None]/1+.35)**.45 # gentle levelling, also circular
X=X/np.abs(X).max();sf.write('raw.wav',X,SR)
import subprocess,re
def lufs(f):o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-900:];return float(re.search(r'I:\s+(-?[\d.]+) LUFS',o)[1])
G=10**((-14-lufs('raw.wav'))/20)
for _ in range(4):
    Y=X*G;Y=np.where(np.abs(Y)>.6,np.sign(Y)*(.6+.24*np.tanh((np.abs(Y)-.6)/.24)),Y);sf.write('mix.wav',Y,SR,subtype='PCM_24');l=lufs('mix.wav');G*=10**((-14-l)/20)
print('LUFS',l,'peak',np.abs(Y).max(),'join step',np.abs(Y[0]-Y[-1]).max(),'usual step',np.abs(np.diff(Y[-2000:],axis=0)).max())
