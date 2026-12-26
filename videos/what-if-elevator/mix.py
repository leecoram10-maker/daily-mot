# All sound is made here from scratch (no samples, no credits). Follows floors.json, so it stays in step with the picture.
import numpy as np,json,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;D=63;N=SR*D;t=np.arange(N)/SR;r=np.random.default_rng(3)
fl=np.interp(t,np.arange(6301)/100,json.load(open('floors.json')))
ROOF,STOP,DING,SNAP,CRASH=15.95,50.4,52.9,54.0,62.35
L=np.zeros(N);Rr=np.zeros(N)
def bp(x,a,b,o=2):
    s=butter(o,[a,b],'band',fs=SR,output='sos') if a and b else butter(o,a or b,'high' if a else 'low',fs=SR,output='sos');return sosfilt(s,x)
def env(*k):return np.interp(t,[a for a,_ in k],[b for _,b in k])
def add(x,at,g=1,pan=0):
    i=int(at*SR);j=min(N,i+len(x));L[i:j]+=x[:j-i]*g*min(1,1-pan);Rr[i:j]+=x[:j-i]*g*min(1,1+pan)
def bed(x,g=1,w=None):
    global L,Rr;L=L+x*g;Rr=Rr+(w if w is not None else x)*g
def T(d):return np.arange(int(d*SR))/SR
nz=lambda d:r.standard_normal(int(d*SR));
def bell(f,d,p=((1,1),(2.76,.45),(5.4,.2))):
    x=T(d);return sum(a*np.sin(2*np.pi*f*m*x)*np.exp(-x*(3+m*1.3)/d*1.4) for m,a in p)*np.minimum(1,x/.003)
# motor: pitch climbs with the floor number
up=env((0,1),(STOP-.7,1),(STOP,0),(D,0));f0=(52+15*np.log(np.maximum(fl,1)))*np.where(t<STOP-.7,1,np.interp(t,[STOP-.7,STOP],[1,.25]));ph=2*np.pi*np.cumsum(f0)/SR
mot=sum(np.sin(ph*k+k)*a for k,a in((1,1),(2,.55),(3,.3),(4.02,.2),(6,.1)))*(1+.12*np.sin(2*np.pi*11*t));bed(mot*up,.055)
n1,n2=r.standard_normal(N),r.standard_normal(N)
rum=lambda n:bp(n,None,150)*3;bed(rum(n1)*env((0,.5),(15,.7),(17,1),(48,1.1),(STOP,0),(D,0)),.085,rum(n2)*env((0,.5),(15,.7),(17,1),(48,1.1),(STOP,0),(D,0)))
# wind once outside, thins out near space, roars on the way down
def wind(n):
    lo=bp(n,180,700);hi=bp(n,700,2600);g=.75+.25*np.sin(2*np.pi*.31*t+1)*np.sin(2*np.pi*.13*t)
    return lo*g*env((0,0),(ROOF,0),(ROOF+.4,1),(28,1.25),(36,1.3),(44,.7),(49,.12),(STOP,.0),(SNAP,0),(55.2,.6),(57,1.7),(60,3),(CRASH,4.4),(CRASH+.01,0),(D,0))+hi*env((0,0),(ROOF,0),(ROOF+.4,.45),(33,.6),(44,.3),(49,0),(SNAP,0),(56,.35),(59,1.5),(CRASH,3.6),(CRASH+.01,0),(D,0))
bed(wind(n1),.12,wind(n2))
# floor beams going past, soft tick each floor in the building
for f in range(2,41):
    a=np.interp(f,fl[:int(16*SR)],t[:int(16*SR)]);x=T(.16);add(bp(nz(.16),90,420)*np.sin(np.pi*x/.16)**2,a-.09,.42)
    if f%5==0:add(bell(1320,.35),a,.05)
# lift music, small tinny ceiling speaker; it never stops, not even in space
def ep(f,d,v=1):x=T(d);return v*(np.sin(2*np.pi*f*x+1.1*np.exp(-x*5)*np.sin(2*np.pi*f*2*x))+.25*np.sin(4*np.pi*f*x))*np.exp(-x*2.2)*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.02)
hz=lambda m:440*2**((m-69)/12)
b=60/126;MU=np.zeros(int(66*SR));
def m_(x,at):i=int(at*SR);j=min(len(MU),i+len(x));MU[i:j]+=x[:max(0,j-i)]
CH=[(48,[64,67,71,74]),(45,[64,67,72,76]),(50,[65,69,72,76]),(43,[65,69,71,76])]
MEL=[[(0,79),(1.5,76),(2.5,74),(3,76)],[(0,72),(1.5,76),(2.5,79),(3,81)],[(0,77),(1,76),(2,74),(3,77)],[(.5,76),(1.5,74),(2.5,71),(3,74)],[(0,83),(1.5,79),(2.5,76),(3,79)],[(0,81),(1,79),(2,76),(3,72)],[(0,74),(1.5,77),(2.5,81),(3,79)],[(0,74),(1,71),(2,67)]]
for bar in range(35):
    at=bar*4*b;ba,c=CH[bar%4]
    for q,n in((0,ba),(1.5,ba+7),(2,ba),(3.5,ba+7)):m_(ep(hz(n),.5,.55),at+q*b)
    for q in(0,1.5,3):[m_(ep(hz(n),.42,.17),at+q*b) for n in c]
    for q,n in MEL[bar%8]:m_(ep(hz(n),.75,.34),at+q*b)
    for q in range(8):x=T(.05);m_(bp(nz(.05),6000,None)*np.exp(-x*90)*(.10 if q%2 else .05),at+q*b/2)
MU=bp(MU,260,3400);rate=env((0,1),(SNAP,1),(SNAP+.15,1.25),(56.8,.32),(57.6,.05),(D,.05));pos=np.cumsum(rate)/SR;mu=np.interp(pos,np.arange(len(MU))/SR,MU)
bed(mu*env((0,1),(ROOF,1),(ROOF+.05,.25),(ROOF+.5,.75),(24,.6),(33,.62),(47,.6),(STOP,.6),(51,.85),(SNAP,.85),(57.4,.5),(57.7,0),(D,0)),.16)
# tension drone from floor 41
dr=sum(np.sin(2*np.pi*f*t+i)*(1+.4*np.sin(2*np.pi*(.11+.03*i)*t)) for i,f in enumerate((49,49.6,73.6,98.3,146.5)));bed(dr*env((0,0),(ROOF+1,0),(22,.35),(40,.8),(49.8,1.35),(STOP,.0),(STOP+.6,.12),(SNAP,.1),(57,.9),(CRASH,1.8),(CRASH+.01,0),(D,0)),.042)
def beep(f=1050,d=.13):x=T(d);return (np.sin(2*np.pi*f*x)+.2*np.sin(6*np.pi*f*x))*np.minimum(1,x/.004)*np.minimum(1,(d-x)/.03)
add(bp(nz(.03),1200,None)*np.exp(-T(.03)*150),.93,.25);add(beep(),.96,.14)
for q in(14.98,):add(bell(1568,1.4),q,.3);add(bell(1318,1.4),q+.22,.0)
def boom(d,f0,f1,k=5):x=T(d);return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*14))/SR)*np.exp(-x*k)
def metal(d,s):
    q=np.random.default_rng(s);x=T(d);return sum(np.sin(2*np.pi*f*x+q.random()*6)*np.exp(-x*q.uniform(3,11)) for f in q.uniform(180,3800,26))/8
def debris(d,n,s):
    q=np.random.default_rng(s);o=np.zeros(int((d+.6)*SR))
    for a in q.random(n)**1.6*d:
        c=metal(.3,int(q.integers(1e6)))*q.uniform(.1,.5);i=int(a*SR);o[i:i+len(c)]+=c
    return o
# through the roof
add(boom(1.3,150,38),ROOF,.85);add(metal(1.6,4),ROOF,.55,-.15);add(bp(nz(.9),200,6000)*np.exp(-T(.9)*6),ROOF,.35,.1);add(debris(1.5,26,8),ROOF+.1,.4,.15)
x=T(.7);add(bp(nz(.7),3500,None)*np.exp(-x*9)*(r.random(len(x))>.985)*6,ROOF+.05,.3,.3)
for i in range(14):add(beep(820+(i*317)%640,.09),20.5+i*.19,.1,.1)
# alarm bell, then left ringing far away
x=T(9.2);al=sum(np.sin(2*np.pi*f*x)*a for f,a in((1890,1),(2540,.6),(3720,.35)))*(.35+.65*np.abs(np.sin(2*np.pi*9*x)))*np.interp(x,[0,.05,3,5,9.2],[0,1,.8,.28,0]);add(al,23.9,.085,-.1)
# cloud whoosh, jet, ice
x=T(3.4);add(bp(nz(3.4),300,1500)*np.sin(np.pi*x/3.4)**2,31.7,.34)
x=T(4.2);j=bp(nz(4.2),110,900)*np.exp(-((x-1.9)/.95)**2);wh=np.sin(2*np.pi*np.cumsum(1500-420*np.tanh((x-1.9)*2.2))/SR)*np.exp(-((x-1.8)/.6)**2)*.10;pn=np.interp(x,[1,3],[0,1]);i=int(37.7*SR);y=(j+wh)*.62;L[i:i+len(y)]+=y*(1-pn*.6);Rr[i:i+len(y)]+=y*(.4+pn*.6)
for a in 41.9+r.random(95)*7.6:d=r.uniform(.02,.07);x=T(d);add((np.sin(2*np.pi*r.uniform(2400,7000)*x)*.5+bp(nz(d),3000,None)*.6)*np.exp(-x*r.uniform(60,150)),a,r.uniform(.05,.2),r.uniform(-.6,.6))
# stop: clunk, near silence, creak, ding
add(boom(.8,95,36,6),STOP,.7);add(metal(.9,21),STOP,.22)
def creak(d,f,s):x=T(d);p=np.cumsum(f*(1+.25*np.sin(2*np.pi*1.3*x+s)+.03*np.interp(x,np.linspace(0,d,40),np.random.default_rng(s).standard_normal(40))))/SR;return bp(np.sign(np.sin(2*np.pi*p))*(.4+.6*np.abs(np.sin(2*np.pi*7*x))),300,2200)*np.sin(np.pi*x/d)
add(creak(.9,95,2),51.5,.10,-.3);add(creak(.5,140,5),53.45,.12,.3)
add(bell(1568,1.6),DING,.34);add(bell(1244,1.6),DING+.3,.34)
# cable snap
x=T(.9);add(np.sin(2*np.pi*np.cumsum(240+2600*np.exp(-x*7))/SR)*np.exp(-x*5),SNAP-.03,.4,.1);add(bp(nz(.12),900,None)*np.exp(-T(.12)*45),SNAP-.03,.85);add(metal(1.2,33),SNAP,.4);add(boom(.9,130,40),SNAP,.55)
for q in(55.3,56.9,58.4,59.7,60.7,61.5):add(creak(.8,80+q%7*9,int(q)),q,.16,r.uniform(-.4,.4));add(metal(.5,int(q*10)),q+.2,.14,r.uniform(-.4,.4))
x=T(3.0);add(np.sin(2*np.pi*np.cumsum(1250-300*x)/SR)*(x/3)**2*np.minimum(1,(3-x)/.01),CRASH-3,.05)
# beams whipping past just before the end, then impact and dust
for i in range(12):add(bp(nz(.07),150,1500)*np.hanning(int(.07*SR)),61.9+i*.037,.4)
x=T(.64);add(boom(.64,170,30,4),CRASH,1.25);add(bp(nz(.64),60,5200)*np.exp(-x*8),CRASH,.75);add(metal(.64,77),CRASH,.6)
m=np.stack([L,Rr],1);fo=np.ones(N);k=int(.12*SR);fo[-k:]=np.linspace(1,0,k);fo[:240]=np.linspace(0,1,240);m*=fo[:,None]
m=np.tanh(m*1.5)/1.5
import soundfile as sf;sf.write('mix0.wav',m,SR,subtype='FLOAT')
o=subprocess.run('ffmpeg -hide_banner -i mix0.wav -af ebur128 -f null -'.split(),capture_output=True,text=True).stderr;I=float(o.split('I:')[-1].split('LUFS')[0])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix0.wav','-af',f'volume={-13.8-I}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=false','-ar','48000','mix.wav'],check=True)
o=subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null -'.split(),capture_output=True,text=True).stderr;print(o[o.rfind('Integrated'):])
y=m*10**((-14-I)/20);print('level per 2s',[round(float(20*np.log10(np.sqrt((y[i:i+2*SR]**2).mean())+1e-9))) for i in range(0,N,2*SR)])
