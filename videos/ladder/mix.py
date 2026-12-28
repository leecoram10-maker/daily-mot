import json,subprocess,numpy as np,soundfile as sf
SR=44100;N=int(63*SR);A='audio/';TL=json.load(open('timeline.json'));P=TL['phrases'];W=TL['words']
def load(f,ch=2):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar',str(SR),'-ac',str(ch),'t.wav'],check=True);x,_=sf.read('t.wav',dtype='float32');return x
db=lambda d:10**(d/20)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def norm(x,peak):return x*db(peak)/np.abs(x).max()
raw,_=sf.read('vo.wav',dtype='float32')
# even out shouted and quiet lines a little, phrase by phrase, so none gets lost
v=raw.copy();ref=rms(raw[np.abs(raw)>.01])
for i,p in enumerate(P):
    a=int(max(0,p['s']-.05)*SR);b=int(min(63,p['e']+.12)*SR);d=np.clip((ref-rms(raw[a:b]))*.55,-4,6);n=int(.02*SR);g=np.full(b-a,db(d));g[:n]=np.linspace(1,db(d),n);g[-n:]=np.linspace(db(d),1,n);v[a:b]*=g
vo=v*db(-17-rms(v[np.abs(v)>.01]));
for w in W:
    if 'fuck' in w['w'].lower():
        a=int((w['s']-.03)*SR);b=int((w['e']+.02)*SR);n=int(.025*SR);k=np.full(b-a,db(2.5));k[:n]=np.linspace(1,db(2.5),n);k[-n:]=np.linspace(db(2.5),1,n);vo[a:b]*=k
vo=np.stack([vo,vo],1)
mus=load(A+'music.mp3')[:N];mus=mus*db(-20-rms(mus))
t=np.arange(N)/SR
wd=lambda p,s:next(w['s'] for w in W if w['p']==p and s in w['w'].lower())
S_=lambda i:P[i]['s'];E_=lambda i:P[i]['e']
def auto(pts):return np.interp(t,[a for a,_ in pts],[b for _,b in pts])
FW=[];F=E_(39)+.12
g=auto([(0,.9),(S_(2),.6),(E_(3),.6),(S_(4)-.03,0),(E_(4),0),(S_(5),.8),(S_(6),.35),(E_(7),.35),(S_(8),.8),(E_(14),1),(S_(16),.3),(E_(16),.3),(S_(17),1.1),(E_(17),1),(S_(19),.5),(E_(20),.5),(S_(21),.9),(E_(23),1),(S_(25),.5),(S_(26)-.04,0),(E_(27),0),(S_(28),1),(E_(32),1),(E_(33),1),(S_(34)-.05,0),(E_(36),0),(S_(37),.35),(S_(39),.3),(S_(40),0),(F,0),(F+.08,1.2),(62.4,1.2),(63,.5)])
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
    thud(f-.02,-10);put(tone(88,40,.4,-13,6),f-.02,fo=.1);clank(f,-25,.18);whoosh(f-.17,-24,.16)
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
def bark(at,a=-17):
    put(tone(520,240,.11,a,14),at,fo=.03);put(noise(.09,a-4,25,4),at,fo=.03);put(tone(470,220,.1,a-3,14),at+.17,fo=.03);put(noise(.08,a-7,25,4),at+.17,fo=.03)
def pant(a,b,lv=-30):
    for q in np.arange(a,b,.17):put(noise(.09,lv,18,3),q,fo=.03)
def catch(at,a=-10):thud(at,a);clank(at,a-14,.12)
def crick(a,b,lv=-40):# crickets
    for q in np.arange(a,b,.62):
        for k in range(4):put(tone(4300,4300,.025,lv,30),q+k*.045,fo=.01)
crick(0,S_(6),-38);crick(S_(8),S_(26),-41);crick(S_(28),S_(33),-41)
for k in range(5):clank(.02+k*.22,-22,.1)
stretch(S_(1)+.2,.3,-29,240,400)
put(pop,wd(2,'got'),fo=.02);put(pop,wd(3,'yeah'),fo=.02);clank(S_(2)+.1,-27,.12)
[put(tone(1900,1700,.03,-25,60),S_(4)+k*.3,fo=.01) for k in range(4)];put(tone(420,380,.18,-25,8),S_(4)+.75,fo=.05);put(tone(400,360,.18,-26,8),S_(4)+1.0,fo=.05)
creak(S_(5)+.05,.35,-24);steps(S_(5)+.3,E_(5),-23,.12);thud(E_(5)-.05,-13);clank(E_(5),-24,.2)
click(S_(6)-.02,-12);pad((41,48),S_(6),E_(7)-S_(6),-29);[stretch(S_(7)+.1+k*.22,.12,-25,500,900) for k in range(2)]
bell(m(79),wd(8,'dec'),-22,3,.9)
whoosh(S_(9)+.15,-20,.55);catch(S_(9)+.72,-11);bell(m(76),S_(10),-24,3,.7)
[bell(m(n),wd(11,'same')+k*.05,-22,3,.8) for k,n in enumerate((79,84))]
whoosh(S_(12),-23,.25);beep(wd(12,'play'),-24,880,.08);beep(wd(12,'play')+.1,-24,1320,.12)
[bell(m(n),wd(13,'them')+k*.05,-22,3,.8) for k,n in enumerate((79,84))];click(S_(13)+.2,-22);click(S_(13)+.33,-22)
bell(m(88),wd(14,'great'),-24,4,.8)
whoosh(wd(15,'want')-.25,-22,.25);put(pop,wd(15,'want')-.2,fo=.02);thud(S_(16),-13);bell(m(84),wd(16,'nine'),-21,3,.8)
ching(S_(17),-20);claps(S_(17),S_(17)+.8,-31);[thud(S_(17)+.35+k*.39,-19) for k in range(4)]
steps(S_(18),E_(18),-24,.27);bell(m(74),wd(19,'evening'),-24,3,.7);put(pop,wd(19,'having'),fo=.02);put(pop,wd(20,'yeah'),fo=.02);stretch(S_(20)+.1,.4,-28,260,420)
whoosh(S_(21),-23,.25);bark(wd(21,'dog')-.05,-16);bark(S_(22)+.45,-19);bark(S_(22)+1.15,-21);pant(S_(22),E_(23),-29)
for k in range(5):put(noise(.11,-22,14,5),wd(22,'licking')+k*.2,fo=.04)
bell(m(79),wd(23,'love'),-23,3,.8);put(pop,wd(24,'what'),fo=.02);pant(S_(24),S_(26),-32)
clank(S_(25)+.3,-24,.12);bell(2600,S_(26)+.12,-19,5,.7)
beat(S_(27),-15);beat(S_(27)+.6,-15);stretch(wd(27,'called'),.7,-27,420,200);pant(S_(27),E_(27),-33);put(pop,wd(27,'biscuit')+.1,fo=.02)
steps(S_(28),E_(28),-21,.24);creak(S_(28)+.3,.4,-26);bark(S_(28)+.9,-24)
heave(S_(29),.45,-24);heave(S_(29)+.55,.45,-24);creak(S_(29)+.2,.4,-24)
put(noise(.07,-15,20,4),S_(30)+.05,fo=.04);put(pop,wd(31,'life'),fo=.02);[bell(m(n),S_(32)+k*.08,-21,2.6,1) for k,n in enumerate((67,72,76,79))]
steps(S_(33),E_(33),-21,.31)
for k,n in enumerate((79,81,83,84,83,81,79)):put(tone(m(n),m(n),.17,-27,3),S_(33)+.2+k*.22,fo=.05)
pad((45,52),S_(34)-.05,E_(34)-S_(34)+.1,-25);whoosh(S_(34)+.2,-22,.5);put(norm(S['sting'],-16),S_(34)+.95-O['sting'],dur=.7+O['sting'],fo=.3);thud(S_(34)+.95,-8)
stretch(S_(35),1.8,-28,420,140);[beat(q,-14) for q in np.arange(S_(35),E_(35),.6)];clank(S_(35)+.1,-26,.12)
thud(wd(36,'carried'),-9);thud(wd(36,'telly'),-9)
rumble(S_(37)-.05,1.2,-19);put(tone(900,1300,.4,-25,3),S_(37)+.75,fo=.1);thud(S_(37)+1.12,-13);rumble(S_(38),S_(40)-S_(38),-31);bark(S_(37)+1.2,-24)
put(tone(180,240,.9,-24,.6),S_(38)+.15,fo=.1);thud(S_(38)+1.08,-17)
put(pop,S_(39),fo=.02);beat(S_(40),-17)
thud(F+.02,-9);[bell(m(n),F+.04+k*.07,-21,2.4,1.1) for k,n in enumerate((67,72,76,79))]
whoosh(F+.75,-19,.5);catch(F+1.27,-8);creak(F+1.4,.4,-25)
thud(F+2.0,-10);bark(F+2.15,-19);put(pop,F+2.3,fo=.02);put(pop,F+2.45,fo=.02);pant(F+2.4,62.8,-33);bark(F+3.5,-24)
# everything else ducks 4 dB while he's talking
dk=np.convolve(1-.38*np.clip(env/.05,0,1),np.ones(1323)/1323,'same')[:,None];out=vo+(out-vo)*dk
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
