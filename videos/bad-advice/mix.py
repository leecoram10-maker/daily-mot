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
vo=v*db(-17-rms(v[np.abs(v)>.01]));vo=np.stack([vo,vo],1)
mus=load(A+'music.mp3')[:N];mus=mus*db(-20-rms(mus))
t=np.arange(N)/SR
wd=lambda p,s:next(w['s'] for w in W if w['p']==p and s in w['w'].lower())
S_=lambda i:P[i]['s'];E_=lambda i:P[i]['e']
def auto(pts):return np.interp(t,[a for a,_ in pts],[b for _,b in pts])
pull=wd(4,'out')-.1;pul=wd(45,'out')-.1;sp=wd(20,'spine')-.12;ck=wd(24,'click')-.1;sd=wd(22,'down');nk=wd(32,'neck');X=E_(46)
g=auto([(0,.9),(.3,1.0),(S_(1)-.1,1),(S_(2)-.1,1.1),(E_(2)+.1,1.1),(S_(3),.8),(pull-.05,.8),(pull+.03,0),(S_(7)-.2,0),(S_(7)-.1,.6),(E_(7)+.1,.6),(S_(8)-.05,0),(S_(9)-.2,0),(S_(9)-.1,.95),(E_(11)+.1,.95),(E_(11)+.2,0),(S_(14)-.1,0),(S_(14),.6),(E_(14)+.1,.6),(E_(14)+.15,0),(S_(16)-.2,0),(S_(16)-.1,.85),(E_(18),.85),(S_(19)-.05,.5),(sp-.05,.5),(sp,0),(S_(21)-.2,0),(S_(21)-.1,.8),(E_(21)+.05,.8),(E_(21)+.15,0),(S_(23)-.2,0),(S_(23)-.1,1.0),(ck-.03,1.0),(ck,0),(S_(26)-.2,0),(S_(26)-.1,.7),(E_(27)+.05,.8),(S_(28)-.15,.8),(S_(28)-.1,0),(S_(29)-.2,0),(S_(29)-.1,.75),(E_(30)+.1,.75),(S_(31)-.1,.6),(E_(31)+.1,.6),(S_(32)-.15,0),(S_(33)-.2,0),(S_(35)-.15,0),(S_(35)-.1,.9),(S_(36)-.1,1.1),(E_(39)+.15,1.1),(E_(39)+.22,0),(S_(44)-.15,0),(S_(44)-.05,.85),(pul-.05,.85),(pul+.03,0),(X+.1,0),(X+1.42,0),(X+1.5,1.05),(62.6,1.05),(63,.7)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.35),(pull,.35),(pull+.05,1.1),(S_(12)-.05,1),(S_(12),.4),(E_(13),.4),(S_(14),.9),(S_(33)-.1,.9),(S_(33),.15),(E_(34),.15),(S_(35),.9),(E_(42),.9),(S_(43),.3),(S_(44)-.1,.15),(S_(44),.9),(63,.9)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
for q in(.32,.78,1.2):clank(q,-32,.2)
put(pop,S_(1)+.02,fo=.02)
for k in range(2):put(tone(300-60*k,240-60*k,.14,-24,9),S_(1)+.06+k*.15,fo=.04)
put(pop,S_(2)+.12,fo=.02)
for k,n in enumerate((72,76,79,84)):bell(m(n),S_(2)+.12+k*.06,-24,4,.7)
# the bloke
for k in range(4):put(tone(100,48,.09,-15+k,20),S_(3)-.05+k*.35,fo=.03)
put(norm(S['sting'],-21),S_(3)+.55-O['sting'],dur=.6+O['sting'],fo=.3)
stretch(pull-.3,.3,-27,300,700);put(pop*1.4,pull,fo=.02);put(tone(110,36,.7,-15,5),pull+.02,fo=.3)
bell(m(88),S_(5)-.05,-23,4,.8);whoosh(S_(5)-.16,-24,.2)
whoosh(S_(6)-.2,-21,.24);bell(m(96),S_(6)+.75,-25,5,.5)
# yeah
for k in range(2):put(tone(330,220,.09,-24,16),S_(7)+.1+k*.45,fo=.02)
for k in range(4):beat(S_(8)+.15+k*.46,-19)
stretch(E_(8)-.45,.5,-30,500,760)
# the lesson
for p,c in((9,-19),(10,-18)):whoosh(S_(p)-.13,c,.26);clank(S_(p)+.1,-22,.3);put(pop,S_(p)+.12,fo=.02)
stretch(S_(10)+.05,.4,-27,200,110)
for k in range(2):swing(S_(11)-.05+k*.57,-19)
# wrong
for k in range(2):put(tone(150-20*k,110-20*k,.2,-19,6),wd(12,'wrong')+.02+k*.16,fo=.05)
put(tone(90,50,.5,-15,5),S_(13)-.08,fo=.2)
for k in range(3):swing(S_(14)+k*.95,-26)
pz=wd(14,'wrong')
whoosh(pz-.27,-20,.24)
for k in range(2):beep(pz+.02+k*.14,-22,190,.11)
put(tone(130,42,.5,-14,6),S_(15)-.1,fo=.1)
for k in range(2):beat(S_(15)+.05+k*.42,-19)
for k in range(1):swing(S_(16)+.1,-22)
grunt(S_(16)+.2,.4,-31)
for k in range(5):put(noise(.03,-19,110,2),S_(17)-.02+k*.2,fo=.01)
swing(S_(18)+.1,-26);stretch(S_(18)+.3,.4,-29,140,240)
stretch(S_(19),1.1,-25,130,420);grunt(S_(19)+.1,.9,-30,110,160)
snap(sp,-8);thud(sp,-13);put(norm(S['sting'],-21),sp-O['sting'],dur=.7+O['sting'],fo=.3);beep(sp+.35,-25,520,.08);beep(sp+.5,-25,520,.08)
# until he leaves
for k in range(2):swing(S_(21)+.1+k*1.0,-26)
stretch(S_(22)+.05,.4,-26,110,80);thud(S_(22)+.42,-14);put(pop,sd+.1,fo=.02)
for k in range(4):
    for q in range(3):put(noise(.022,-24-q*2,90,3),sd+.42+k*.35+q*.045,fo=.01)
for k in range(9):clank(S_(23)-.1+k*.118,-27,.1);put(tone(300+35*k,320+35*k,.05,-26,20),S_(23)-.1+k*.118,fo=.02)
snap(ck,-6);put(tone(80,40,.5,-14,5),ck,fo=.2);put(tone(2400,2380,1.0,-37,2),ck+.1,fo=.3)
for k in range(3):stretch(S_(25)+.0+k*.32,.22,-28,200+30*k,160)
put(tone(260,120,.4,-23,4),wd(25,'meant'),fo=.1)
put(pop,S_(26),fo=.02);bell(m(84),S_(26)+.05,-26,5,.4);a=wd(26,'already');put(pop,a,fo=.02);put(tone(240,150,.3,-22,5),a+.02,fo=.08)
# no escape
for k in range(4):put(tone(110,58,.06,-20,26),S_(27)-.05+k*.37,fo=.02);stretch(S_(27)+.1+k*.37,.1,-31,300,260)
whoosh(S_(28)-.12,-18,.2);boing(S_(28)+.05,-23,140,.35);put(norm(S['sting'],-20),S_(28)+.02-O['sting'],dur=.8+O['sting'],fo=.4)
stretch(S_(29)+.02,.35,-24,220,480);clank(S_(29)-.1,-24,.3)
put(tone(400,200,.2,-26,8),S_(30)+.0,fo=.05)
for k in range(3):clank(S_(30)+.1+k*.23,-28,.15)
for k in range(24):put(tone(500+260*((k*7)%5),900+200*((k*3)%4),.04,-31,20),S_(31)-.05+k*.07,fo=.02)
whoosh(S_(32)-.16,-19,.22);put(tone(130,48,.35,-16,7),S_(32)-.05,fo=.1);put(pop,nk-.08,fo=.02)
for k in range(3):put(tone(700-90*k,420,.07,-25,14),nk+.35+k*.1,fo=.02)
# it spreads
put(tone(70,46,1.4,-19,2),S_(33)-.05,fo=.3);bell(m(45),S_(33)+.3,-22,2.4,1.0)
for k in range(2):whoosh(S_(33)+.05+k*.12,-28,.2)
for k in range(2):put(tone(120,60,.12,-18,16),S_(34)+.1+k*.42,fo=.03)
a=wd(34,'nod')+.1;put(pop,a,fo=.02);put(tone(160,70,.5,-17,5),a,fo=.15)
for a in(-.14,-.01,.10):put(noise(.05,-19,60,3),S_(35)+a,fo=.02)
thud(S_(35)+.24,-9);clank(S_(35)+.24,-26,.3)
q=S_(36)-.1
while q<E_(39)+.1:
    swing(q,-24 if q<S_(39)-.1 else -20);q+=1.12 if q<S_(39)-.1 else .5
whoosh(S_(39)+.25,-17,.4);thud(E_(39)+.1,-10);clank(E_(39)+.1,-17,.35)
# the lad
T4=S_(40)-.1;pad((60,64,67,72,76),T4,E_(42)-T4+.1,-24,.4)
for k in range(4):put(tone(110,58,.06,-24,26),S_(40)-.05+k*.39,fo=.02)
for k,n in enumerate((84,88,91,96,100)):bell(m(n),S_(41)-.08+k*.08,-26,3,1.0)
for k in range(2):bell(m(91+5*k),S_(41)+.45+k*.8,-29,5,.5)
put(pop,S_(42)+.15,fo=.02);bell(m(96),S_(42)+.17,-23,3,.9)
# leave it... leave it...
for k in range(5):beat(S_(43)+.05+k*(.46-.03*k),-20+k)
a=E_(43);stretch(a-.1,.75,-27,240,900);put(tone(2300,2500,.8,-38,1),a-.1,fo=.2);snap(a+.5,-22)
for k in range(3):put(tone(100,48,.09,-15+k,20),S_(44)-.0+k*.33,fo=.03)
stretch(pul-.3,.3,-27,300,700);put(pop*1.4,pul,fo=.02);put(tone(110,36,.6,-15,5),pul+.02,fo=.3)
whoosh(S_(46)-.2,-21,.24);bell(m(96),S_(46)+.75,-25,5,.5)
# poster, tear
whoosh(X+.5,-24,.2);bell(m(72),X+.75,-22,4,.7);whoosh(X+1.03,-24,.16);put(tone(220,140,.25,-22,7),X+1.18,fo=.06)
put(pop,X+2.0,fo=.02);sob(X+1.62,-25);bell(m(84),X+2.02,-25,3,.8);sob(X+2.3,-27)
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
