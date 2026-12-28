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
F=E_(46)+.2;mv=wd(4,'fuck');ft=wd(8,'fart');lk=wd(27,'locks');gf=wd(40,'fuck');vo_=wd(41,'voice')
g=auto([(0,.95),(E_(3)-.1,.95),(mv-.05,.35),(mv,0),(S_(5)-.1,0),(S_(5),.8),(E_(7),1),(ft-.1,.9),(ft-.05,0),(S_(9)-.2,0),(S_(9)-.1,.75),(E_(10),.75),(S_(11)-.1,0),(E_(11)+.2,0),(S_(12)-.1,.6),(E_(18),.7),(E_(19)+.2,.85),(S_(20)-.1,1),(wd(22,'fuck')-.1,.9),(wd(22,'fuck'),0),(E_(22)+.3,0),(S_(23)-.1,.95),(E_(25),.8),(wd(26,'off')-.1,.6),(wd(26,'off')-.05,0),(S_(28)-.15,0),(S_(28)-.05,.9),(E_(33)+.1,1.05),(E_(36)+.2,1.05),(S_(37)-.1,.6),(E_(38),.55),(S_(39)-.1,.0),(E_(40)+.3,0),(S_(41),0),(F-.05,0),(F,1.15),(62.3,1.15),(63,.4)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.8),(mv-.05,.8),(mv,.2),(S_(5),.8),(S_(11)-.1,.8),(S_(11),.2),(S_(12),.7),(wd(26,'off')-.1,.7),(wd(26,'off'),0),(S_(29)-.1,0),(S_(29),.7),(E_(38),.8),(S_(39),.1),(S_(41),0),(F,0),(F+.1,.7),(63,.7)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
heave(.1,.4,-29);clank(.55,-30,.2);put(pop,S_(1),fo=.02);clank(S_(1)+.35,-28,.2);put(pop,S_(2),fo=.02);bell(m(84),S_(2)+.03,-25,4,.7)
put(tone(520,240,1.2,-25,1.5),S_(3),fo=.2);thud(E_(3)-.02,-13);clank(E_(3)-.02,-23,.3)
heave(S_(4),.7,-27);thud(mv,-10);put(norm(S['sting'],-19),mv-O['sting'],dur=1.0+O['sting'],fo=.5);put(pop,wd(4,'move'),fo=.02)
heave(S_(5)-.05,.6,-25,100,150);grunt(S_(7)-.05,.95,-23,110,190);stretch(S_(7),.95,-26,220,700);clank(S_(7)+.2,-29,.2)
buzz(ft-.02,.16,-17,104);buzz(ft+.17,.12,-18,92);
for k in range(7):buzz(ft+.36+k*.055,.05,-15-k,84-3*k)
put(noise(.8,-30,3,30),ft+.4,fo=.3);bell(m(72),E_(8)+.14,-25,3,.8)
bell(m(91),wd(9,'bloke'),-23,4,.8);put(pop,S_(9)+.35,fo=.02);clank(E_(9)-.2,-31,.2)
beat(S_(10)+.1,-20);beat(S_(10)+.6,-19)
thud(S_(11),-12);put(tone(62,44,1.4,-15,1.4),S_(11),fo=.4)
put(tone(700,420,.2,-26,9),wd(12,'close'),fo=.05);bell(m(76),wd(13,'long'),-25,3,.8);put(pop,wd(13,'long'),fo=.02)
put(tone(300,300,.05,-28,20),S_(14)-.1,fo=.02);grunt(S_(15)-.12,.2,-30);
for k in range(2):put(tone(180,140,.05,-27,24),S_(17)+k*.3,fo=.02)
thud(S_(18)-.03,-15);bell(m(84),S_(18)+.02,-23,3,.9)
for k in range(4):put(tone(170,110,.045,-24-2*k,24),S_(19)+k*.2,fo=.02)
for k in range(4):clank(S_(20)+.05+k*.27,-25,.22);stretch(S_(20)+k*.27,.2,-29,200,340)
snip(wd(21,'clips'),-13);snip(wd(21,'clips')+.12,-15);clank(wd(21,'clips'),-22,.25);a=wd(22,'did');thud(wd(22,'fuck'),-14);put(tone(220,110,.35,-18,5),a,fo=.08);put(pop,a,fo=.02)
for k in range(12):put(noise(.02,-24,140,2),S_(23)-.05+k*.1,fo=.01)
bell(m(79),E_(23)-.1,-23,2.5,1.0)
put(pop,S_(24),fo=.02);put(pop,wd(25,'one'),fo=.02);beat(S_(25)+.05,-20)
for q in(S_(26)+.2,S_(26)+.4):buzz(q,.06,-28,120)
put(noise(.05,-13,50,3),wd(26,'off')-.05,fo=.02);put(tone(120,50,.6,-14,5),wd(26,'off')-.05,fo=.2)
put(norm(S['door'],-15),S_(27)-.12-O['door'],dur=.6,fo=.2);clank(lk+.04,-12,.4);thud(lk+.04,-13)
for p in(28,30,34):whoosh(S_(p)-.2,-22,.22);thud(S_(p)-.03,-12);bell(m(72+(p-28)),S_(p),-23,3,.9)
wind(S_(29)-.12,E_(29)+.2,-24,8);buzz(S_(29)-.1,E_(29)-S_(29)+.25,-29,140)
claps(E_(31)-.5,E_(31)+.15,-27,22)
for k in range(3):put(tone(1500,1500,.04,-29,20),S_(32)+k*.12,fo=.01)
a=wd(33,'tension');put(pop,a,fo=.02);stretch(a,.6,-25,300,620)
a=wd(35,'beard');put(pop,a,fo=.02)
for k in range(5):put(tone(3600+400*(k%2),4300,.05,-27,12),a+.12+k*.11,fo=.01)
for k,n in enumerate((67,72,76,79,84)):bell(m(n),S_(36)-.08+k*.07,-21,2.6,1.2)
claps(S_(36),E_(36)+.25,-23,28);crowd(S_(36)-.1,E_(36)+.25,-20,8)
for k in range(4):put(tone(230,150,.045,-25,24),S_(37)-.05+k*.2,fo=.02)
bell(m(76),S_(38)-.1,-25,2.5,.9)
beat(S_(39)-.05,-16);thud(gf,-10);rumble(gf,1.0,-22);clank(gf,-20,.4);put(tone(1100,1094,1.2,-37,1),E_(40)+.1,fo=.4)
wind(S_(41)-.13,F-.05,-37,30);beat(vo_+.05,-17);beat(vo_+.6,-17)
stretch(S_(42)+.2,.7,-29,130,190);put(norm(S['sting'],-21),wd(42,'along')-O['sting'],dur=.7+O['sting'],fo=.3)
put(tone(140,96,.16,-20,12),S_(44)-.12,fo=.05);bell(m(60),E_(46)-.1,-25,2.5,.7)
thud(F,-9);whoosh(F-.05,-16,.6);clank(F+.02,-16,.4)
for k,n in enumerate((60,64,67,72,76)):bell(m(n),F+.0+k*.07,-20,2.2,1.3)
put(pop,F+.75,fo=.02);put(pop,F+.95,fo=.02);heave(F+1.4,.5,-28);heave(F+1.9,.5,-29,80,110)
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
