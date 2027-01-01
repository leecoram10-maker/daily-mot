import json,subprocess,numpy as np,soundfile as sf
SR=44100;N=int(62*SR);A='audio/';TL=json.load(open('timeline.json'));P=TL['phrases'];W=TL['words']
def load(f,ch=2):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar',str(SR),'-ac',str(ch),'t.wav'],check=True);x,_=sf.read('t.wav',dtype='float32');return x
db=lambda d:10**(d/20)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def norm(x,peak):return x*db(peak)/np.abs(x).max()
raw,_=sf.read('vo.wav',dtype='float32')
# even out shouted and quiet lines a little, phrase by phrase, so none gets lost
v=raw.copy();ref=rms(raw[np.abs(raw)>.01])
for i,p in enumerate(P):
    a=int(max(0,p['s']-.05)*SR);b=int(min(62,p['e']+.12)*SR);d=np.clip((ref-rms(raw[a:b]))*.55,-4,6);n=int(.02*SR);g=np.full(b-a,db(d));g[:n]=np.linspace(1,db(d),n);g[-n:]=np.linspace(db(d),1,n);v[a:b]*=g
vo=v*db(-17-rms(v[np.abs(v)>.01]));
for w in W:
    if any(k in w['w'].lower() for k in('fuck','bludc')):
        a=int((w['s']-.03)*SR);b=int((w['e']+.02)*SR);n=int(.025*SR);k=np.full(b-a,db(2.5));k[:n]=np.linspace(1,db(2.5),n);k[-n:]=np.linspace(db(2.5),1,n);vo[a:b]*=k
vo=np.stack([vo,vo],1)
mus=load(A+'music.mp3')[:N];mus=mus*db(-20-rms(mus))
t=np.arange(N)/SR
wd=lambda p,s:next(w['s'] for w in W if w['p']==p and s in w['w'].lower())
S_=lambda i:P[i]['s'];E_=lambda i:P[i]['e']
def auto(pts):return np.interp(t,[a for a,_ in pts],[b for _,b in pts])
FW=[w['s'] for w in W if any(k in w['w'].lower() for k in('fuck','bludc'))];F=E_(45)+.12
g=auto([(0,1.1),(E_(0),1.1),(S_(1)-.05,0),(S_(2)-.05,0),(S_(2),.8),(wd(6,'two')-.1,.8),(wd(6,'two'),0),(S_(7)-.05,0),(S_(7),1),(S_(8),.9),(wd(10,'bin')-.02,1.1),(wd(10,'bin')+.03,0),(S_(12)-.05,0),(S_(12),.3),(E_(13),.3),(S_(14),0),(S_(17)-.05,0),(S_(17),1.15),(E_(18),1.1),(S_(19)-.05,0),(S_(20)-.05,0),(S_(20),1),(E_(20),1),(S_(21),.5),(S_(22),1.15),(E_(23),1.15),(S_(24),.5),(S_(25),1.15),(E_(26),1.1),(S_(27)-.05,0),(S_(32)-.05,0),(wd(32,'wheelie')-.05,0),(wd(32,'wheelie'),.8),(E_(32),1.1),(S_(33)-.05,0),(S_(40)-.05,0),(S_(40),.8),(wd(41,'slow')-.1,.8),(wd(41,'slow')-.03,0),(S_(42)-.05,0),(S_(42),1),(S_(43)-.06,1),(S_(43)-.02,0),(F-.05,0),(F,1.1),(62,1.1)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.25),(63,.25)]);out+=amb*db(-37-rms(amb))*ga[:,None]
def put(x,at,gain=0,dur=None,fo=.15):
    x=x.copy()
    if dur:x=x[:int(dur*SR)]
    n=min(int(fo*SR),len(x));x[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];out[i:i+len(x)]+=x*db(gain)
def onset(x,th=.25):return np.argmax(np.abs(x).max(1)>th*np.abs(x).max())/SR
S={k:load(A+k+'.mp3') for k in['clang','door','sting']};O={k:onset(x) for k,x in S.items()}
def tone(f0,f1,d,a,dec):
    u=np.arange(int(d*SR))/SR;f=f0+(f1-f0)*u/d;y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*dec);n=60;y[:n]*=np.linspace(0,1,n);return np.stack([y,y],1).astype('f')*db(a)
rng=np.random.default_rng(3)
def noise(d,a,dec,lp=6):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(lp)/lp,'same')*np.exp(-np.arange(len(y))/SR*dec);y/=np.abs(y).max();return np.stack([y,y],1).astype('f')*db(a)
def organ(notes,d,a,rel=.4):# church organ: stacked harmonics, slight detune, short echo
    n=int(d*SR);u=np.arange(n)/SR;L=np.zeros(n);Rr=np.zeros(n)
    for f in notes:
        for h,w in((1,1),(2,.6),(3,.25),(4,.3),(.5,.5),(6,.08)):L+=w*np.sin(2*np.pi*f*h*1.001*u+h);Rr+=w*np.sin(2*np.pi*f*h*.999*u+2*h)
    e=np.minimum(1,u/.05)*np.minimum(1,(d-u)/rel);y=np.stack([L*e,Rr*e],1)
    for dl,gg in((.031,.35),(.067,.3),(.113,.22),(.19,.15)):k=int(dl*SR);z=np.zeros_like(y);z[k:]=y[:-k];y=y+gg*z
    return (y/np.abs(y).max()*db(a)).astype('f')
pop=tone(420,900,.09,-16,28)
def whoosh(at,a,d=.22):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,len(y)))**2;y=y/np.abs(y).max()*db(a);put(np.stack([y,y],1).astype('f'),at,fo=.02)
def bell(f,at,a,dec=3.2,d=1.2):
    n=int(d*SR);u=np.arange(n)/SR;y=sum(w*np.sin(2*np.pi*f*h*u)*np.exp(-u*dec*(1+.6*i)) for i,(h,w) in enumerate(((1,1),(2,.45),(3,.18),(4.02,.1))));y[:90]*=np.linspace(0,1,90);y=y/np.abs(y).max()*db(a);z=y.copy()
    for dl,gg in((.083,.22),(.171,.14)):k=int(dl*SR);z[k:]+=gg*y[:-k]
    put(np.stack([z,np.roll(z,40)],1).astype('f'),at,fo=.2)
m=lambda n:440*2**((n-69)/12)
def rumble(at,d,a,lp=60):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(lp)/lp,'same');y=np.convolve(y,np.ones(lp)/lp,'same');u=np.arange(len(y))/SR;y*=np.minimum(1,u/.02)*np.exp(-u*2.0)*(1+.5*np.sin(u*23));y/=np.abs(y).max();put(np.stack([y,np.roll(y,300)],1).astype('f')*db(a),at,fo=.3)
def pad(notes,at,d,a,rel=.3):put(organ([m(n) for n in notes],d,a,rel),at,fo=.1)
def boing(at,a,f0=150,d=.55):
    n=int(d*SR);u=np.arange(n)/SR;f=f0*(1+.9*np.exp(-u*5))*(1+.28*np.sin(2*np.pi*(15-9*u)*u));y=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(4*np.pi*np.cumsum(f)/SR);y*=np.exp(-u*5);y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(a),at,fo=.05)
def drum(at,d,a):# snare-ish roll that builds
    q=0
    while q<d:put(noise(.05,a-9+9*q/d,45,3),at+q,fo=.02);q+=.055
def buzz(at,d,a,f=118):
    n=int(d*SR);u=np.arange(n)/SR;y=sum(np.sin(2*np.pi*f*h*u*(1+.004*np.sin(13*u))+h)/h for h in range(1,9))+.25*rng.normal(size=n);y*=np.minimum(1,u/.03)*np.minimum(1,(d-u)/.04);y/=np.abs(y).max();put(np.stack([y,np.roll(y,60)],1).astype('f')*db(a),at,fo=.02)
def meow(at,a,d=.42,lo=520,hi=800):
    n=int(d*SR);u=np.arange(n)/SR;f=np.interp(u/d,[0,.3,1],[lo,hi,lo*.82]);ph=2*np.pi*np.cumsum(f)/SR;w=np.interp(u/d,[0,.35,1],[.3,1,.25]);y=np.sin(ph)+w*.8*np.sin(2*ph)+w*.55*np.sin(3*ph)+.2*np.sin(4*ph);y*=np.sin(np.linspace(0,np.pi,n))**.7;y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(a),at,fo=.03)
def wind(a,b,lv,lp=26):
    n=int((b-a)*SR);y=rng.normal(size=n);y=np.convolve(y,np.ones(lp)/lp,'same');u=np.arange(n)/SR;y*=(.55+.45*np.sin(u*2.6-1))*np.minimum(1,u/.15)*np.minimum(1,(b-a-u)/.2);y/=np.abs(y).max();put(np.stack([y,np.roll(y,900)],1).astype('f')*db(lv),a,fo=.02)
def ping(at,a,f=2300):put(tone(f,f*1.25,.16,a,16),at,fo=.02)
def snip(at,a):put(noise(.03,a,90,2),at,fo=.01);put(tone(3100,2500,.05,a-4,50),at,fo=.01)
def beep(at,a=-22,f=1480,d=.07):put(tone(f,f,d,a,3),at,fo=.02)

def stretch(at,d,a,f0=240,f1=620):# rubbery squeak of a muscle being asked for more
    n=int(d*SR);u=np.arange(n)/SR;f=np.interp(u/d,[0,1],[f0,f1])*(1+.05*np.sin(2*np.pi*34*u));p=2*np.pi*np.cumsum(f)/SR;y=np.sin(p)+.45*np.sin(2*p)+.25*np.sin(3*p);y*=np.minimum(1,u/.02)*np.minimum(1,(d-u)/.04);y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(a),at,fo=.02)
def siren(a,b,lv):
    n=int((b-a)*SR);u=np.arange(n)/SR;f=np.where((u/.42)%2<1,960,770)*np.interp(u,[0,b-a],[1.02,.97]);p=2*np.pi*np.cumsum(f)/SR;y=np.sin(p)+.3*np.sin(3*p);y*=np.minimum(1,u/.05)*np.minimum(1,(b-a-u)/.15);y/=np.abs(y).max();put(np.stack([y,np.roll(y,200)],1).astype('f')*db(lv),a,fo=.02)
def sob(at,a,f=560):
    for k in range(3):put(tone(f*(1-.07*k),f*.72*(1-.07*k),.13,a,7),at+k*.17,fo=.04)
def glass(at,a):
    put(noise(.22,a,16,2),at,fo=.08)
    for k in range(6):put(tone(2600+rng.integers(0,2600),2400,.12,a-7,24),at+.02+k*.035,fo=.03)

def clank(at,g,d=.35):put(norm(S['clang'],g),at-O['clang'],dur=d+O['clang'],fo=.2)
def thud(at,g=-10):put(tone(105,38,.26,g,13),at,fo=.05);put(noise(.12,g-5,26,6),at,fo=.04)
def beat(at,g=-17):put(tone(78,44,.11,g,17),at,fo=.03);put(tone(70,42,.11,g-3,17),at+.16,fo=.03)
def grunt(at,d,a,f0=105,f1=135):# strained voice-ish buzz through two resonances
    n=int(d*SR);u=np.arange(n)/SR;f=np.interp(u/d,[0,.5,1],[f0,f1,f0*.9])*(1+.03*np.sin(2*np.pi*27*u));p=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(h*p)*(np.exp(-((h*f-620)/260)**2)+.7*np.exp(-((h*f-1100)/200)**2)+.12/h) for h in range(1,18));y*=np.minimum(1,u/.04)*np.minimum(1,(d-u)/.06);y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(a),at,fo=.03)
def swing(at,a=-23):whoosh(at,a,.26);clank(at+.17,a-6,.2)
def snap(at,a=-9):
    for k in(0,.035,.06):put(noise(.03,a-k*60,130,2),at+k,fo=.01)
    put(tone(900,240,.09,a-6,30),at,fo=.03)
def crowd(a,b,lv,rate=5.5):# a hall full of people: band-passed noise with a restless swell
    n=int((b-a)*SR);L=[]
    for c in range(2):
        y=rng.normal(size=n);y=np.convolve(y,np.ones(14)/14,'same');y=y-np.convolve(y,np.ones(70)/70,'same');u=np.arange(n)/SR;y*=.7+.18*np.sin(u*rate+c)+.12*np.sin(u*rate*2.7+2*c);L.append(y)
    y=np.stack(L,1);y*=(np.minimum(1,u/.12)*np.minimum(1,(b-a-u)/.15))[:,None];put((y/np.abs(y).max()*db(lv)).astype('f'),a,fo=.05)
def claps(a,b,lv,k=26):
    for q in np.arange(a,b,1/k):put(noise(.02,lv-rng.uniform(0,9),160,3),q+rng.uniform(0,.03),fo=.008)
def chord(at,lv,notes=(48,55,60,63,66)):# the inside of a piano that has just been dropped
    for i,n in enumerate(notes):bell(m(n),at+i*.006,lv-i*.6,1.5,2.0)
def pianodrop(at,k=0):
    n=int(.42*SR);u=np.arange(n)/SR;f=np.interp(u/.42,[0,1],[1500,320]);put(np.stack([np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,u/.04)]*2,1).astype('f')*db(-25),at-.44,fo=.03)
    thud(at,-11+k);rumble(at,1.1,-23+k);clank(at,-19+k,.6);chord(at+.01,-20+k);chord(at+.03,-22+k,(37,38,42,49,73,78,85));put(noise(.18,-19+k,20,3),at,fo=.05);clank(at+.16,-22,.3)
def heave(at,d=.42,a=-27,lo=95,hi=135):grunt(at,d,a,lo,hi);stretch(at,d*.9,a-3,150,260)
# the plan
def baa(at,d,a,f0=330):
    n=int(d*SR);u=np.arange(n)/SR;f=f0*(1+.07*np.sign(np.sin(2*np.pi*8.5*u)))*np.interp(u/d,[0,.2,1],[.9,1.08,.8]);p=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(h*p)*(np.exp(-((h*f-850)/330)**2)+.6*np.exp(-((h*f-1900)/380)**2)+.15/h) for h in range(1,12));y*=(.65+.35*np.sin(2*np.pi*8.5*u))*np.minimum(1,u/.04)*np.minimum(1,(d-u)/.1);y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(a),at,fo=.03)
def steps(a,b,g=-25,dt=.24):
    for q in np.arange(a,b,dt):put(tone(180,110,.05,g,24),q,fo=.02)
for i,f in enumerate(FW):# every one lands
    k=0
    thud(f-.05,-10+k);put(tone(88,40,.4,-13+k,6),f-.05,fo=.1);clank(f-.03,-25+k/2,.18);whoosh(f-.17,-24,.16)
# the plan for this one
def creak(at,d,a,f0=190,f1=420):
    stretch(at,d,a,f0,f1);put(noise(d*.7,a-10,4,4),at,fo=.05)
def plant(at,a=-9):thud(at,a);put(noise(.05,a-3,70,2),at,fo=.02);clank(at,a-15,.12)
def mumble(a,b,lv,f=125):# somebody talking, none of it getting through
    q=a;k=0
    while q<b-.08:
        grunt(q,.13,lv,f*(1+.18*np.sin(k*2.1)),f*(1.15+.2*np.sin(k*1.3)));q+=.155;k+=1
def ching(at,a=-21):[bell(m(n),at+k*.05,a,3,1) for k,n in enumerate((72,76,79))]
def click(at,a=-12):put(noise(.02,a,150,2),at,fo=.008);put(tone(3300,2700,.05,a-6,45),at,fo=.02);clank(at,a-5,.16)
def ratchet(at,a=-14,n=6):[put(noise(.014,a,200,2),at+k*.032,fo=.006) for k in range(n)];click(at+n*.032+.02,a+3)
def crash(at,a=-20):
    for k in range(9):clank(at+k*.07+.02*(k%3),a-k*.7-3*(k%2),.3);put(tone(1500+260*(k%4),1400,.2,a-9,14),at+k*.07,fo=.05)
def pen(a,b,lv=-27):
    for q in np.arange(a,b,.085):put(noise(.06,lv,25,3),q,fo=.02)
def ring(at,n=2,a=-25):
    for q in range(n):
        for k in range(6):put(tone([1180,1480][k%2],[1180,1480][k%2],.055,a,3),at+q*.6+k*.062,fo=.02)
def wail(at,d,a=-23):# a man coming apart down a phone speaker
    for k in np.arange(0,d,.42):put(tone(430,300,.34,a,2.2),at+k,fo=.08);put(tone(860,600,.3,a-9,2.5),at+k,fo=.08)
def car(a,b,lv=-33):rumble(a,b-a,lv)
def rainy(a,b,lv):
    wind(a,b,lv,5);[put(noise(.02,lv-4-rng.uniform(0,8),160,3),q,fo=.008) for q in np.arange(a,b,.03)]
def murmur(a,b,lv):[mumble(a+.07*k,b,lv-2*k,f) for k,f in enumerate((105,140,190))]
def rustle(at,d,a):[put(noise(.09,a-rng.uniform(0,5),14,2),at+q,fo=.03) for q in np.arange(0,d,.075)]
def laugh(at,n,a,f=210):[grunt(at+k*.14,.1,a-k*.6,f*(1.25-.06*k),f*(1.05-.05*k)) for k in range(n)]
def whisper(a,b,lv):
    q=a
    while q<b:put(noise(.075,lv-rng.uniform(0,4),20,2),q,fo=.03);q+=.105
def mic(at,a=-27):stretch(at,.35,a,1500,1750)
def truck(a,b,lv):
    rumble(a,b-a,lv);n=int((b-a)*SR);u=np.arange(n)/SR;y=sum(np.sin(2*np.pi*(46-3*u)*h*u+h)/h for h in range(1,9));y*=np.sin(np.linspace(0,np.pi,n))**.8;y/=np.abs(y).max();put(np.stack([y,np.roll(y,200)],1).astype('f')*db(lv),a,fo=.1)
def jingle(at,a=-20):[bell(m(n),at+k*.045,a-(k%3)*2,.5,1.6) for k,n in enumerate((103,100,106,101,105))]
def purr(a,b,lv):
    n=int((b-a)*SR);u=np.arange(n)/SR;y=np.convolve(rng.normal(size=n),np.ones(60)/60,'same')*(.5+.5*np.sign(np.sin(2*np.pi*25*u)));y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(lv),a,fo=.08)
def P_(q):put(pop,q,fo=.02)
# an electric motor: two whines and tyre hiss. rev = (start pitch, end pitch)
def ev(a,b,lv,f0=300,f1=420):
    n=int((b-a)*SR);u=np.arange(n)/SR;f=np.linspace(f0,f1,n)*(1+.012*np.sin(2*np.pi*7*u));p=2*np.pi*np.cumsum(f)/SR;h=np.convolve(rng.normal(size=n),np.ones(8)/8,'same');y=np.sin(p)+.5*np.sin(2.02*p)+.25*np.sin(5.1*p)+.5*h;y*=np.minimum(1,u/.05)*np.minimum(1,(b-a-u)/.07);y/=np.abs(y).max();put(np.stack([y,np.roll(y,90)],1).astype('f')*db(lv),a,fo=.02)
def ding(at,a=-17):bell(m(100),at,a,4,1);bell(m(100)*1.005,at+.11,a-3,4,1)
def sleigh(at,n=4,a=-24):[jingle(at+k*.21,a) for k in range(n)]
def nn(a,b,lv):
    k=0
    while a+k*.33<b-.05:
        d=min(.33,b-a-k*.33);f=960 if k%2==0 else 720;put(tone(f,f,d,lv,.4),a+k*.33,fo=.03);put(tone(f*2,f*2,d,lv-9,.4),a+k*.33,fo=.03);k+=1
def fwk(a,b,g=-27,sp=.62):
    q=a;k=0
    while q<b:
        put(noise(.35,g,9,2),q,fo=.2);thud(q,g+4);stretch(q-.22,.2,g-8,700,1500) if q>a+.3 else None
        for j in range(5):put(noise(.02,g-6-j,160,2),q+.18+j*.045,fo=.01)
        q+=sp*(1+.35*((k*7%5)/5));k+=1
def hiss(at,d=.3,a=-20):put(noise(d,a,5,2),at,fo=.05);beep(at+d-.06,a+2,1650,.06)
def msg(at,a=-17):bell(m(91),at,a,7,.5);bell(m(96),at+.09,a-1,6,.6)
def vib(at,d=.3,a=-15):buzz(at,d,a,150)
def suck(at,a=-20):
    for k in range(3):put(noise(.16,a-k*2,9,2),at+k*.24,fo=.06);put(tone(1900,2900,.07,a-5,18),at+k*.24+.12,fo=.01)
def psss(at,d=.7,a=-15):
    x=noise(d+.1,a,2.2,1);x[1:]=x[1:]-.85*x[:-1];put(x,at,fo=.25);stretch(at+d*.55,.25,a-10,900,420)
def brum(a,b,lv,f0,f1):pass
def dd(at,a=-15):bell(m(88),at,a,2.2,1);bell(m(84),at+.32,a,1.8,1.3)
def says(p,w,f=-13):P_(wd(p,w)-.05);thud(wd(p,w)-.03,f)
ev(0,E_(0)+.03,-23,520,640);siren(0,E_(0),-35);whoosh(wd(0,'police')-.15,-20,.35);P_(wd(0,'wheelie')-.03)
says(1,'yuh',-8);P_(S_(1));whoosh(S_(2)-.06,-25,.16);P_(wd(2,'need')-.05);laugh(S_(3)+.1,5,-25);whoosh(S_(4),-24,.16);jingle(S_(4)+.35,-21);says(5,'fast',-9);whoosh(S_(6)-.06,-25,.16);P_(wd(6,'two')-.05);[click(wd(6,'two')+k*.3,-24) for k in range(2)]
whoosh(S_(7),-23,.2);[bell(m(n),wd(7,'church')+k*.07,-22,2.5,1) for k,n in enumerate((84,88,91,96))]
ev(S_(8)-.05,E_(8)+.05,-27,190,330);stretch(S_(8)+.05,.3,-26,500,800);stretch(S_(8)+.4,.25,-26,800,500);ev(S_(9)-.05,wd(10,'bin'),-25,300,620);wail(S_(9)+.1,.7,-27)
q=wd(10,'bin');thud(q,-4);crash(q+.02,-18);clank(q,-15,.4);rustle(q+.1,.4,-22);[thud(q+.35+k*.17,-20) for k in range(3)];bell(m(93),S_(11),-24,2.5,1);bell(m(96),S_(11)+.12,-25,2.5,1)
[put(tone(2100,2000,.03,-22,30),S_(12)+k*.25,fo=.01) for k in range(13)];P_(S_(12));thud(wd(12,'no')-.03,-11);P_(S_(13));thud(wd(13,'no')-.03,-9);[beat(q,-17) for q in np.arange(S_(13),E_(13),.45)]
[beep(S_(14)+k*.09,-22,f,.07) for k,f in enumerate((941,1209,1336,1477))];wind(S_(15)+.2,S_(16)-.02,-15,14);P_(wd(15,'wind')-.1)
msg(S_(16)+.05);vib(S_(16)+.05,.3,-20);whoosh(wd(16,'video')-.12,-23,.18)
ev(S_(17)-.05,E_(18)+.06,-24,520,680);P_(S_(17));P_(wd(18,'church')-.05);[beat(S_(19)+k*.42,-17) for k in range(4)];ev(S_(20)-.05,E_(20)+.06,-25,600,640);bell(m(96),wd(20,'wave'),-22,2.5,1)
msg(S_(21));P_(S_(21));ev(S_(22)-.05,E_(23)+.05,-25,480,760);truck(S_(22)-.05,S_(23)+.6,-25);P_(wd(22,'bus')-.05);nn(wd(23,'bus'),wd(23,'bus')+.1,-60);put(tone(240,100,.6,-23,2.5),wd(23,'lose'),fo=.2);murmur(S_(23),E_(23),-33)
msg(S_(24));P_(S_(24));ev(S_(25)-.05,E_(26)+.05,-26,400,560);ev(S_(25)-.05,E_(26)+.05,-29,310,450);ev(S_(25)-.05,E_(26)+.05,-30,560,700);crowd(S_(25),E_(26)+.05,-29);says(26,'big',-11)
says(27,'marg',-5);[thud(S_(28)+k*.2,-14) for k in range(2)];[click(S_(28)+k*.2,-27) for k in range(2)];P_(S_(28));creak(S_(29)-.03,.35,-25);thud(S_(29),-8);P_(S_(29));[beat(S_(30)+k*.45,-18) for k in range(4)]
whoosh(S_(31)-.06,-24,.16);rustle(wd(31,'hand')-.3,.3,-24);P_(wd(31,'hand')-.05);sob(E_(32)-.25,-24);[bell(m(n),wd(32,'beaut')+k*.07,-23,2.5,1) for k,n in enumerate((84,88,91,96))]
bell(m(60),S_(33),-18,1.2,1.5);P_(S_(33));ev(S_(34)-.05,E_(34),-26,420,190);put(tone(300,180,.3,-25,4),S_(35),fo=.1);P_(S_(35));click(S_(35)+.02,-18);P_(S_(36));thud(S_(36)-.02,-12);put(noise(.12,-20,18,5),wd(37,'teeth'),fo=.05);thud(wd(37,'teeth')-.02,-10)
rumble(S_(38)-.05,.7,-24);[put(tone(2100,2000,.03,-23,30),S_(39)+.2+k*.22,fo=.01) for k in range(3)];boing(wd(39,'which'),-25,220,.35);jingle(S_(40)+.3,-21);whoosh(S_(40),-24,.16);says(41,'slow',-10)
creak(S_(42)-.03,.4,-25);[bell(m(n),S_(42)+.3+k*.11,-25,2.5,1) for k,n in enumerate((96,100,96,103))];steps(S_(42)+.4,E_(42)-.1,-24,.3);put(tone(260,80,.8,-20,2.2),S_(43),fo=.2);says(43,'gone',-7);wind(S_(43),E_(44),-30,16);whoosh(S_(44),-23,.2);rustle(S_(44)+.1,.3,-25);P_(S_(45));ching(wd(45,'milk'),-23)
ev(F,62,-23,300,520);siren(F+.2,62,-35)
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.77:level=false:attack=2:release=60,aresample=48000",'-t','62','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
