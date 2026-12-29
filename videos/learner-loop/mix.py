# Every sound is made here from the same simulation as the picture. The whole 63 s is worked out as a circle.
import numpy as np,json,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;T=63;n=SR*T;Z=np.load('sim.npz');TL=json.load(open('timeline.json'));rg=np.random.default_rng(5)
ST=60.95 # engine is off here: start working from this moment so the join at 0 is mid-flow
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
    ph=np.cumsum(f*(1+rough*jit))/SR;o=np.zeros(n)
    for k in range(1,nh+1):
        fr=k*f/2;amp=sum(g*np.exp(-((fr-c)/w)**2) for c,w,g in formants)+.5/k
        amp*=(1 if k%2==0 else .42)*(1/(1+np.exp((fr-(900+2600*load))/260)))*(fr<9000)
        o+=amp*np.sin(2*np.pi*k*ph/2+r.random()*6.28)
    puls=(.5+.5*np.cos(2*np.pi*ph))**3;return o,puls
g=smooth(I('g'),35);c=smooth(I('c'),25);b=smooth(I('b'),30);v=I('v');rpm=smooth(I('rpm'),12);live=smooth((I('rpm')>330).astype(float)*(1-((t>59.6)&(t<61.95))),30)
load=np.clip(g*(1-.35*c)+.05,0,1)
f=np.maximum(rpm,200)/30*1.32 # a touch higher than life so phone speakers can carry it
e,p=engine(f,load,[(170,70,1.),(430,130,1.2),(820,220,.8),(1500,400,.35)],36,.012,1)
lvl=.26+.2*np.clip(rpm/6000,0,1)+.62*load
eng=np.tanh(e*(.35+.75*load))*lvl+filt(noise,300,3800)*p*(.05+.22*load)*np.clip(rpm/3500,.3,1.2)
eng*=live
out=np.zeros(n);side=np.zeros(n);out+=eng*.62
# off-throttle burble
seg=np.clip(-np.gradient(smooth(I('g'),50))*SR*.12,0,1);bur=smooth(seg,90);out+=filt(noise*(rg.random(n)<.012)*14,90,1400)*bur*np.clip((rpm-2500)/2500,0,1)*.5
# the supercar: faster, smoother, comes and goes with distance
gap=I('gap');near=1/(1+(np.abs(gap)/9)**1.5);vr=np.gradient(smooth(gap,120))*SR*2.237+v;moving=np.abs(vr)
rr=np.interp(t,[0,1.9,2.1,2.35,3,3.2,3.45,4.6,5,5.9,6.6,7.6,7.7,9,9.1,11,14,18,18.6,19,25,26,35,36,37.2,38.5,39.5,46,49,52.5,55,57.5,58.6,58.95,59.4,59.42,60.1,60.45,60.7,61.9,62.3,63],[1300,1300,4200,1500,1500,4600,1500,1500,6000,6000,8200,8800,5600,8800,6000,8600,8000,7000,3000,4300,4300,3000,5000,8600,8800,8000,7000,7000,7600,7200,6000,1500,1500,5200,8800,5800,8800,4000,3600,3600,1300,1300])
hid=((t>26)&(t<35.2))|((t>40)&(t<45.5));e2,p2=engine(smooth(rr,40)/60*5*(1-.0011*np.clip(np.gradient(smooth(gap,200))*SR,-60,60)),np.full(n,.8),[(420,200,1.),(900,300,1.1),(1900,600,.6)],22,.004,2)
rv=np.tanh(e2*.8)*near*smooth(np.where(hid,0,np.where((t>18.6)&(t<25),.35+.3*(np.sin(2*np.pi*1.0*t)>0),1.)),120)*np.clip(rr/7000,.16,1)*.55;pan=np.clip(-.55+0*gap,-1,1);out+=rv*.85;side+=rv*.35
# one-shots, wrapped round the circle
def put(at,x,a=1,pn=0):
    i=(int(round(((at-ST)%T)*SR))+np.arange(len(x)))%n;np.add.at(out,i,x*a);np.add.at(side,i,x*a*pn)
E=lambda d:np.arange(int(d*SR))/SR
def nz(d,lo,hi,seed=0):x=np.random.default_rng(seed).standard_normal(int(d*SR));return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def clunk(fq,d=.09,s=0):x=E(d);return np.sin(2*np.pi*fq*x*(1+.6*np.exp(-x*60)))*np.exp(-x*45)+nz(d,500,4500,s)*np.exp(-x*110)*1.1
for i,(a0,b0) in enumerate(TL['C']):put(a0,clunk(150,s=i),.5,.3);put(b0,clunk(210,s=i+50),.32,.3)
for i,(a0,b0) in enumerate(TL['B']):put(a0,clunk(120,s=i+100),.45,-.1);put(b0,clunk(180,s=i+150),.25,-.1)
for i,(a0,b0) in enumerate(TL['A']):put(a0,clunk(260,.06,i+200),.26,-.3)
def shift(s):x=E(.16);return nz(.16,900,6000,s)*(np.exp(-((x-.02)/.008)**2)+1.3*np.exp(-((x-.1)/.01)**2))+np.sin(2*np.pi*320*x)*np.exp(-((x-.1)/.02)**2)*.6
for i,a0 in enumerate([1.2,8.2,10.7,12.95,14.95,19.1,36.1,39.6,45.1,47.1,49.1,51.1,57,61.1]):put(a0-.09,shift(i),.5)
# turbo-less, so a cheeky exhaust pop on each upshift
for i,a0 in enumerate([8,10.5,12.75,14.75,45,47,49,51]):x=E(.14);put(a0+.05,nz(.14,150,2200,i+7)*np.exp(-x*38),1.1)
# tyres
sq=np.interp(t,[5.9,6,7,7.6,17.6,17.8,19.2,19.5,27.4,27.8,34.9,35.4,38.5,38.62,40.2,40.36,43.4,43.5,44,44.4,54.6,54.9,57.2,57.5],[0,.6,.5,0,0,.35,.3,0,0,.8,.8,0,0,1,1,0,0,.5,.4,0,0,.55,.7,0])
w=1+.05*np.sin(2*np.pi*1.7*t)+.02*np.interp(np.arange(n),np.arange(0,n,2400),rg.standard_normal(len(range(0,n,2400))))
base=np.where((t>27)&(t<36),760+160*g,np.where((t>38)&(t<41),1080-150*(t-38.5),880));base=smooth(base,60);q=np.cumsum(base*w)/SR
ty=(np.tanh(1.6*np.sin(2*np.pi*q)+.7*np.sin(2*np.pi*q*1.503)+.5*np.sin(2*np.pi*q*2.02))*.5+filt(noise,700,2600)*.8);out+=ty*smooth(sq,40)*np.where((t>38)&(t<41)|(t>54)&(t<58),.62,.3)
# road and wind
out+=filt(np.roll(noise,9999),80,700)*(v/112)**1.3*.32+filt(np.roll(noise,77777),900,5000)*(v/112)**2.2*.12
# bumps: front axle, back axle, springs
for i,b0 in enumerate([20,22,24]):
    for k in(-.13,.17):x=E(.3);put(b0+k,np.sin(2*np.pi*(62+50*np.exp(-x*30))*x)*np.exp(-x*14)*1.0+nz(.3,200,1600,i)*np.exp(-x*30)*.7,.9)
    x=E(.42);put(b0+.2,np.sin(2*np.pi*np.cumsum(620+190*np.sin(2*np.pi*4.2*x))/SR)*np.sin(np.pi*x/.42)**2*.5,.3)
# supercar scraping its belly
m=(t>18.7)&(t<25);out+=(filt(noise,1800,7000)*(.5+.5*np.sign(np.sin(2*np.pi*9*t)))*smooth(m.astype(float),50))*near*.5
# countdown and go
def beep(fq,d):x=E(d);return (np.sin(2*np.pi*fq*x)+.3*np.sin(4*np.pi*fq*x))*np.minimum(1,x*200)*np.minimum(1,(d-x)*60)
for a0 in(3,4,5):put(a0,beep(660,.14),.3)
put(6,beep(1320,.42),.34)
# nan, unimpressed: walking frame clacks, handbag rattle
for i in range(9):x=E(.05);put(37.8+i*.4,(np.sin(2*np.pi*1900*x)+np.sin(2*np.pi*2750*x))*np.exp(-x*120),.16,.2)
for i in range(5):put(41.55+i*.333,nz(.12,1200,5000,i+30)*np.exp(-E(.12)*40),.45,-.4)
# faults
def buzz(d=.16,fq=196):x=E(d);return np.sign(np.sin(2*np.pi*fq*x))*np.minimum(1,x*200)*np.minimum(1,(d-x)*50)*.5
for a0 in(29.9,33,42,53,59.35):put(a0,beep(520,.07),.22);put(a0+.09,beep(390,.12),.22)
put(59.75,clunk(85,.2,9),1.5);put(59.95,buzz(.28,147),.32);put(60.27,buzz(.5,110),.32)
# stall: shudder, clonk
for i in range(4):put(59.02+i*.115,clunk(70,.12,i+300),.75-.12*i)
# reversing bleeps, starter motor, catch
for i in range(4):put(60.62+i*.36,beep(1180,.16),.12,.4)
x=E(.8);cr=(np.sin(2*np.pi*np.cumsum(330+60*np.sin(2*np.pi*8.5*x))/SR)*.35+nz(.8,250,2400,77)*.8)*(.45+.55*np.sin(2*np.pi*8.5*x)**2)*np.minimum(1,x*60)*np.minimum(1,(.8-x)*30);put(61.2,cr,.55)
# evening birds under it all when it is quiet
for i,a0 in enumerate([.3,1.4,40.9,43.0,58.1,59.62,60.55,61.05,62.6]):
    for k in range(3):x=E(.09);put(a0+k*.12,np.sin(2*np.pi*np.cumsum(3100+500*(i%3)+900*np.sin(np.pi*x/.09))/SR)*np.sin(np.pi*x/.09)**2,.055,.5*(-1)**i)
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
