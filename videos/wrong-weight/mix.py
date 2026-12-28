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
bl=wd(8,'bloke');out_=wd(18,'out');got=wd(3,'got');pk=wd(5,'pick');no=wd(27,'noth');arm=wd(30,'arm');lk=wd(32,'looks')
g=auto([(0,.7),(.4,.8),(S_(2)-.2,.8),(S_(2)-.1,.55),(E_(2),.55),(S_(3)-.2,0),(got-.1,0),(got,.9),(S_(5)-.2,.9),(S_(5)-.1,.6),(S_(6)-.2,.6),(S_(6)-.12,0),(S_(7)-.2,0),(S_(7)-.1,.8),(bl-.2,.8),(bl-.1,0),(S_(11)-.2,0),(S_(11)-.1,.55),(E_(12)+.1,.55),(S_(13)-.1,1.0),(E_(17)+.05,1.0),(E_(17)+.12,0),(S_(19)-.2,0),(S_(19)-.1,.8),(S_(22)-.15,.95),(S_(22),0),(S_(23)-.1,0),(S_(23),.75),(E_(23)+.05,.75),(E_(23)+.15,0),(S_(28)-.2,0),(S_(28)-.1,.85),(S_(29)-.1,.85),(S_(29),0),(S_(33)-.2,0),(S_(33)-.1,1.05),(E_(36),1.05),(E_(36)+.1,0),(S_(39)-.2,0),(S_(39)-.1,.7),(E_(41)+.1,.7),(S_(42)-.1,.95),(E_(43)+.2,.95),(E_(43)+.32,0),(E_(47)+.1,0),(E_(47)+.22,1.15),(62.6,1.15),(63,.7)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.8),(bl-.15,1),(bl-.05,.15),(E_(10)+.1,.15),(E_(10)+.3,1),(out_-.1,1),(out_,.1),(S_(19)-.1,.1),(S_(19),.9),(63,.9)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
# easy reps
for q in(.28,1.3):clank(q,-32,.2)
for k in range(3):put(pop,S_(1)-.08+k*.24,fo=.02);whoosh(S_(1)-.12+k*.24,-27,.14)
for k,n in enumerate((72,76,79,84)):bell(m(n),S_(2)+.05+k*.07,-25,4,.7)
# gone
put(pop,S_(3)-.02,fo=.02);bell(m(48),S_(3)+.05,-19,2.6,1.0);whoosh(got-.2,-22,.2);clank(got+.25,-30,.2);clank(got+.85,-32,.2)
put(pop,S_(4)+.12,fo=.02)
for k in range(4):put(noise(.025,-27,120,2),S_(4)+.02+k*.24,fo=.01)
# the 34s
for k in(0,.09):clank(pk-.05+k,-20,.4)
stretch(pk,.5,-25,140,230);grunt(pk+.02,.5,-27);thud(pk+.64,-8)
put(tone(260,120,.4,-24,4),wd(5,'34'),fo=.1);stretch(wd(5,'34')-.05,.3,-28,170,120)
put(norm(S['sting'],-19),S_(6)-.12-O['sting'],dur=1.0+O['sting'],fo=.4);put(pop,S_(6)+.35,fo=.02)
for k in range(4):beat(S_(6)+.1+k*.42,-20)
for k in range(2):bell(m(88),S_(7)+.1+k*.39,-27,7,.3)
# the bloke
whoosh(bl-.3,-19,.28);put(tone(130,42,.5,-15,6),bl-.06,fo=.1);put(tone(300,300,.05,-26,30),bl-.06,fo=.02)
for k in range(5):beat(S_(9)-.05+k*.55,-19-(1 if k>3 else 0))
bell(m(93),S_(10)-.02,-27,3,.8)
nd=wd(11,'nods')
for k in(.1,.47):put(tone(330,220,.09,-23,16),nd+k,fo=.02)
put(tone(140,60,.12,-16,18),S_(11)-.1,fo=.03);whoosh(S_(12)-.1,-26,.2);bell(m(86),S_(12)+.12,-25,5,.5)
# moving in
for w,n in(('now',76),('you',79),('live',72),('here',84)):
    a=wd(13,w)-.06;put(pop,a,fo=.02);put(tone(150,70,.09,-19,22),a+.02,fo=.02);bell(m(n),a+.02,-28,6,.35)
thud(S_(14)+.28,-12);clank(S_(14)+.28,-24,.3)
for k in range(5):put(noise(.05,-29,40,2),S_(15)+.05+k*.18,fo=.02)
vl=wd(16,'velcro')-.08
for k in range(26):put(noise(.02,-17-abs(k-10)*.35,130,2),vl+k*.0125,fo=.005)
for k in range(4):boing(S_(17)+.05+k*.5,-25,170+25*k,.3)
put(pop,wd(17,'just'),fo=.02);stretch(S_(17)+1.45,.35,-28,300,520)
# headphones: tinny music, then nothing
q=S_(18)-.1
while q<out_-.05:put(noise(.025,-31,120,2),q,fo=.01);q+=.125
put(tone(110,36,.9,-15,4),out_-.03,fo=.3);bell(m(91),out_+.05,-25,3,.9)
# the set
thud(S_(19)+.52,-13)
for k in range(3):clank(S_(20)-.1+k*.4,-28,.2)
grunt(S_(20)-.05,1.15,-28,95,150);stretch(S_(20),1.1,-29,130,330)
for k,n in enumerate((60,64,67,72,79)):bell(m(n),S_(22)-.02+k*.035,-20,3.4,.9)
grunt(S_(22)-.1,.75,-29,130,170);put(pop,S_(22),fo=.02)
for i_,w in enumerate(('warm','set','cool')):
    a=wd(23,w)-.03;put(pop,a,fo=.02);bell(m(84+4*i_),a+.02,-22,6,.4)
# lean in
stretch(S_(24)-.05,.5,-30,90,70);put(tone(70,46,.8,-17,3),S_(24)+.1,fo=.2)
put(tone(640,150,.55,-21,3.5),no-.08,fo=.08)
for k in range(2):beep(no+.5+k*.13,-26,520,.08)
stretch(S_(28)+.05,.85,-27,300,120)
for k in range(5):stretch(S_(29)-.05+k*.27,.14,-29,130,175)
for k in range(4):bell(m(72),wd(29,'come')+k*.2,-28,9,.2)
# left arm
whoosh(arm-.14,-20,.2);put(tone(520,140,.2,-19,6),arm-.12,fo=.04);thud(arm+.12,-6);clank(arm+.12,-15,.5);boing(arm+.2,-24,110,.4);put(pop,wd(30,'home')-.05,fo=.02)
# the noise
ns=S_(31)+.22;grunt(ns,.8,-17,190,330);stretch(ns+.05,.75,-22,420,980);meow(ns+.55,-26,.3,700,980)
for k in range(5):put(tone(95,55,.05,-24,30),S_(32)-.1+k*.36,fo=.02)
whoosh(lk-.12,-23,.24);put(tone(420,260,.16,-23,12),lk+.12,fo=.03);bell(m(45),lk+.24,-23,3,.6)
# help
for k in(.24,.3):put(noise(.05,-17,45,3),S_(33)+k-.1,fo=.02);put(tone(170,80,.09,-15,22),S_(33)+k-.1,fo=.02)
for k in range(4):whoosh(S_(34)-.05+k*.436,-24,.2);clank(S_(34)+.12+k*.436,-25,.25)
for k in range(2):whoosh(S_(36)+k*.96,-27,.4);clank(S_(36)+.35+k*.96,-31,.2)
put(pop,wd(36,'less')-.05,fo=.02)
# after
stretch(S_(37),.35,-27,110,190);put(noise(.35,-29,7,10),S_(37)+.25,fo=.1)
for k in range(12):put(tone(2300,2200,.05,-39,12),S_(38)-.1+k*.12,fo=.02)
put(tone(250,170,.25,-24,6),wd(38,'face')-.02,fo=.06);put(pop,wd(38,'face')-.02,fo=.02)
bell(m(79),S_(39)-.05,-28,5,.4)
tk=wd(42,'takes');whoosh(tk-.08,-21,.24);clank(tk+.02,-22,.3)
for k in range(2):put(tone(1100+300*k,1300+300*k,.09,-30,14),tk+.35+k*.13,fo=.03)
for k in range(2):whoosh(S_(43)+.1+k*1.12,-25,.34);bell(m(72+7*k),S_(43)+.4+k*1.12,-27,5,.4)
# angels
T44=S_(44)-.16;pad((60,64,67,72,76,79),T44,2.3,-22,.5)
for k in range(6):put(tone(110,58,.06,-24,26),T44+.12+k*.37,fo=.02)
for k,n in enumerate((84,88,91,96,100)):bell(m(n),T44+.1+k*.09,-27,3,1.0)
pad((60,64,67,72,76),E_(45)+.12,.36,-23,.05);put(tone(130,42,.4,-13,7),E_(45)+.5,fo=.08);bell(m(93),E_(45)+.52,-27,4,.3)
for k in range(5):put(noise(.02,-31,120,2),S_(46)+.0+k*.21,fo=.01)
# twelves
e=E_(47)+.2;put(norm(S['sting'],-22),e-O['sting'],dur=.5+O['sting'],fo=.3);put(pop,e+.2,fo=.02)
for k in range(4):stretch(e+.05+k*.57,.35,-24,150+20*k,300+40*k);clank(e+.3+k*.57,-28,.18)
grunt(e+.1,.9,-25,130,190);whoosh(e+.93,-19,.24);boing(e+1.12,-20,180,.4);grunt(e+1.45,.8,-25,150,230)
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
