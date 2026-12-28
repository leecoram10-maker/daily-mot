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
FW=[w['s'] for w in W if 'fuck' in w['w'].lower()];F=E_(40)+.15
g=auto([(0,1),(E_(1)+.05,1),(S_(2)-.05,.6),(E_(2)-.1,.6),(E_(2),0),(E_(4)+.1,0),(S_(5)-.05,.5),(E_(5),.5),(S_(6)-.1,1.0),(E_(6)+.05,1.0),(S_(7)-.05,.5),(S_(8)-.1,.5),(S_(8),0),(E_(8)+.1,0),(S_(9)-.1,.8),(E_(10),.95),(E_(11),.6),(S_(12)-.1,.6),(S_(12)-.05,0),(E_(12)+.1,0),(S_(13)-.1,.9),(E_(20),1.1),(S_(21)-.1,.6),(E_(21),.6),(S_(22),.8),(S_(25)-.1,.9),(S_(25)-.05,0),(E_(25),0),(S_(26),.8),(E_(31)-.4,.95),(E_(31)-.35,.0),(S_(32)-.15,0),(S_(32)-.1,1.05),(E_(33)+.1,1.05),(S_(34)-.05,.5),(FW[13]-.05,.5),(FW[13],0),(S_(37)-.1,0),(S_(37),.8),(E_(37)+.1,1),(E_(38),.6),(E_(38)+.1,0),(F-.05,0),(F+.7,0),(F+.75,1.15),(62.3,1.15),(63,.4)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.8),(S_(35)-.1,.8),(S_(35),0),(F+.7,0),(F+.8,.6),(63,.6)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
# the rack
steps(.1,1.0,-27,.39)
for k,n in enumerate((67,72,76,79)):bell(m(n),FW[0]-.02+k*.05,-23,3,1.0)
for k in range(17):put(noise(.02,-24,140,2),S_(1)-.05+k*.12,fo=.01)
put(pop,S_(1)+.15,fo=.02);clank(S_(2)+.02,-22,.3)
beat(E_(2)-.05,-17);thud(S_(3)-.12,-12);thud(S_(3)+.35,-13);put(tone(58,42,1.2,-17,1.2),S_(3)-.1,fo=.4)
put(noise(.5,-30,4,30),S_(4)-.05,fo=.2)
stretch(S_(5)+.1,.4,-29,160,230);put(norm(S['sting'],-17),S_(6)-.08-O['sting'],dur=1.1+O['sting'],fo=.5)
put(pop,S_(6)+.1,fo=.02);a=FW[3]-.12;put(tone(900,300,.32,-24,2),a-.32,fo=.03);thud(a+.02,-9);clank(a+.02,-20,.3);put(pop,wd(6,'shed'),fo=.02)
bell(m(88),S_(7),-24,4,.7);bell(m(91),S_(7)+.12,-24,4,.7)
heave(S_(9)+.25,.7,-25);clank(S_(9)-.05,-22,.25);put(pop,wd(9,'sixty'),fo=.02)
heave(S_(10),.6,-26);heave(S_(10)+.65,.5,-26,110,170);baa(wd(10,'goat')-.02,.75,-16);baa(E_(10)-.2,.45,-21,300);put(pop,wd(10,'goat'),fo=.02)
bell(m(84),wd(11,'warm'),-23,3,.8);put(pop,wd(11,'warm'),fo=.02)
thud(S_(13)-.05,-13);put(pop,wd(13,'two'),fo=.02);put(norm(S['sting'],-21),wd(13,'hundred')-O['sting'],dur=.6+O['sting'],fo=.3)
steps(S_(14)-.05,E_(14),-24,.21);heave(S_(14)+.3,.5,-28)
for k,p in enumerate((15,16,17)):whoosh(S_(p)-.1,-24,.18);clank(S_(p)+.1,-13,.4);thud(S_(p)+.1,-15)
a=wd(18,'plate');clank(a+.05,-9,.5);thud(a+.05,-11);put(pop,a,fo=.02);heave(S_(18)+.3,.35,-26)
for k in range(6):put(pop*.7,S_(19)-.05+k*.121,fo=.02);clank(S_(19)+k*.121,-28,.12)
for k in range(3):put(pop*.6,S_(20)-.1+k*.5,fo=.02);clank(S_(20)+k*.5,-29,.15)
for k in range(2):put(tone(1250,1250,.05,-32,12),FW[8]-.15+k*.08,fo=.01)
beat(S_(21),-19);put(tone(300,170,.4,-24,4),E_(21)-.1,fo=.1);put(tone(420,130,1.3,-25,1.3),S_(22)+.1,fo=.2)
for p in(23,24,26):stretch(S_(p)-.05,.22,-27,300,200);clank(S_(p)+.2,-15,.35);heave(S_(p),.3,-29)
q=FW[9]+.12;whoosh(q,-15,.4);clank(q+.43,-8,.6);thud(q+.43,-8)
steps(S_(27)-.05,E_(27),-27,.24);clank(S_(27)+.3,-26,.2);clank(S_(27)+1.0,-26,.2);put(pop,S_(27)+.15,fo=.02);put(tone(230,120,.35,-19,5),FW[10]+.12,fo=.08)
put(tone(196,185,.5,-23,3),S_(28),fo=.1);bell(m(72),wd(28,'staff'),-23,3,.8)
a=wd(29,'uniform')+.05;whoosh(a-.15,-19,.2);put(pop,a,fo=.02);[bell(m(n),a+k*.05,-22,3,.9) for k,n in enumerate((72,76,79))]
steps(S_(30)-.05,S_(30)+.45,-25,.15);put(pop,wd(30,'toilets')+.05,fo=.02);put(norm(S['sting'],-20),FW[11]-O['sting'],dur=.8+O['sting'],fo=.4);put(pop,wd(31,'know'),fo=.02);put(tone(1100,1092,.6,-37,1),wd(31,'know')+.1,fo=.3)
claps(S_(32)-.1,E_(32),-24,28);crowd(S_(32)-.1,E_(32),-22,8);[bell(m(n),S_(32)-.08+k*.07,-21,2.6,1.2) for k,n in enumerate((67,72,76,79,84))]
for k in range(11):put(tone(4200,4300,.05,-31,18),S_(33)-.05+k*.2,fo=.01);put(tone(5600,5700,.04,-34,20),S_(33)+k*.2,fo=.01)
[bell(m(n),S_(33)+k*.17,-25,3,.8) for k,n in enumerate((76,76,76,76,76,76))];put(pop,FW[12]+.2,fo=.02)
for k in range(7):put(noise(.02,-26,150,2),wd(34,'still')-.1+k*.11,fo=.01)
stretch(FW[13]+.05,.5,-24,520,180);put(pop,FW[13]+.1,fo=.02)
steps(S_(35),E_(35),-24,.39);wind(S_(35)-.1,S_(37)-.1,-38,30)
put(noise(.05,-16,50,3),S_(36)-.1,fo=.02);pad((60,64,67,72,76),S_(36)-.05,1.0,-24,.4)
[bell(m(n),FW[14]+k*.05,-20,2.6,1.2) for k,n in enumerate((72,76,79,84,88))]
clank(S_(38)+.05,-20,.4);heave(S_(38)+.2,.4,-29)
thud(S_(39)-.12,-9);thud(S_(39)+.4,-9);put(tone(54,40,1.5,-15,1.0),S_(39)-.1,fo=.4);put(norm(S['sting'],-20),S_(39)+.95-O['sting'],dur=.7+O['sting'],fo=.3)
put(noise(.5,-31,4,30),S_(40)-.05,fo=.2)
put(tone(700,500,.05,-22,20),F+.38,fo=.01);clank(F+.7,-19,.35)
for k in range(5):clank(F+.74+k*.42,-15,.3);thud(F+.74+k*.42,-15)
steps(F+.75,F+2.0,-26,.24);put(pop,F+.85,fo=.02);put(pop,F+1.0,fo=.02);[bell(m(n),F+.74+k*.07,-21,2.2,1.3) for k,n in enumerate((60,64,67,72,76))];heave(F+1.6,.5,-28)
# everything else ducks 4 dB while he's talking
dk=np.convolve(1-.38*np.clip(env/.05,0,1),np.ones(1323)/1323,'same')[:,None];out=vo+(out-vo)*dk
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
