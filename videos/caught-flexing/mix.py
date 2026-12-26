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
fl=wd(1,'flex');op=wd(5,'opens');bg=wd(12,'down');dr=wd(13,'doctor');sx=wd(16,'flex');hr=wd(16,'harder');any_=wd(17,'anything');fit=wd(19,'fit');th=wd(19,'the');do=wd(19,'doors');xr=wd(21,'x-ray');wv=wd(25,'wave');pt=wd(30,'put');ot=wd(31,'other')-.12;lm=wd(34,'look');fx=wd(35,'flex');al=wd(36,'all');op2=wd(37,'opens')
g=auto([(0,.35),(.5,.45),(S_(3)-.3,.55),(S_(4)-.15,1.0),(op-.2,1.0),(op-.12,0),(S_(13)-.2,0),(S_(15)-.25,0),(S_(15)-.12,.85),(S_(17)-.3,.95),(S_(17)-.2,0),(S_(18)-.2,0),(S_(18)-.08,1.0),(S_(21)-.3,1.05),(S_(21)-.2,0),(S_(22)-.2,0),(S_(22)-.05,.75),(E_(23)+.2,.75),(E_(23)+.35,0),(E_(25)+.3,0),(S_(26)-.15,.7),(E_(28)+.1,.7),(E_(28)+.25,0),(ot,0),(ot+.05,1.0),(S_(32)-.3,1.0),(S_(32)-.2,0),(al-.05,0),(al+.02,.75),(E_(36),.8),(E_(36)+.1,1.2),(op2-.25,1.15),(op2-.18,0),(E_(38)+.6,0),(E_(38)+.75,.4),(63,.35)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.8),(S_(7)-.2,1),(S_(7)-.1,0),(S_(8)-.2,0),(S_(8)-.1,1),(S_(19)-.2,1),(S_(19),.0),(E_(38)+.55,0),(E_(38)+.65,.8),(63,.8)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
# alone, then one flex
for q in(.2,.62):put(tone(300,360,.05,-28,30),q,fo=.02)
whoosh(fl-.1,-20,.24);stretch(fl-.02,.24,-22);boing(fl+.12,-18,190,.4)
whoosh(S_(2)-.05,-26,.2);put(noise(.05,-20,40,3),E_(2)-.02,fo=.02);bell(m(96),S_(2)+.4,-24,6,.4)
for k,n in enumerate((72,76,79,84)):bell(m(n),S_(3)+.12+k*.05,-24,5,.6)
pad((60,64,67,72),wd(4,'unb')-.05,1.5,-29,.5)
for k in range(8):put(tone(120,75,.07,-24,26),wd(4,'unb')+.02+k*.224,fo=.02)
for k in range(4):bell(m(96+[0,4,7,3][k]),S_(4)+.24+k*.42,-26,6,.4)
put(pop,wd(4,'unb')+.27,fo=.02);put(pop,wd(4,'unb')+.57,fo=.02)
# the door, and the shrink
put(norm(S['door'],-13),op-.12-O['door'],dur=.7+O['door']);put(tone(900,170,.42,-15,4),op+.14,fo=.06);put(noise(.3,-26,9,8),op+.16,fo=.1)
for k in range(7):put(tone(82,46,.1,-19,16),S_(6)+.02+k*.24,fo=.03)
for k in(S_(7)-.14,wd(7,'conf')+.12):put(noise(.07,-14,45,2),k,fo=.02);put(tone(3800,5200,.3,-32,5),k+.04,fo=.1)
put(tone(120,50,.16,-14,18),wd(7,'conf')-.02,fo=.04)
for k in range(5):put(tone(130,62,.06,-23,30),S_(8)+.05+k*.27,fo=.02)
put(tone(320,250,.3,-30,4),E_(9)+.06,fo=.1)
for k in range(2):put(tone(480,560,.05,-26,30),E_(11)+.08+k*.16,fo=.02)
# the bag
put(tone(110,40,.24,-9,14),bg-.02,fo=.05);put(noise(.12,-14,28,5),bg-.02,fo=.04);put(noise(.05,-24,60,2),bg+.12,fo=.02)
whoosh(S_(13)-.3,-22,.3);pad((60,64,67,72,76),dr-.05,1.0,-24,.4)
for k,n in enumerate((84,88,91,96)):bell(m(n),dr+.02+k*.05,-19,4.5,.7)
bell(m(48),E_(14)+.05,-20,3,.45);put(tone(330,180,.35,-24,4),E_(14)+.04,fo=.1)
# straighten it
for k in range(3):stretch(S_(15)+.05+k*.4,.3,-27,150,210)
put(noise(.05,-22,40,4),S_(15)-.1,fo=.02)
for k,a in enumerate((S_(16)+.02,sx,hr+.02)):put(norm(S['clang'],-30+2*k),a-O['clang'],dur=.3,fo=.2);stretch(a,.22,-25+1*k,220+90*k,520+160*k);put(tone(120+20*k,48,.16,-19+1.5*k,16),a,fo=.04)
q=S_(17)-.1
while q<E_(17)-.05:
    a=-19 if q<any_ else -26
    put(tone(75,45,.1,a,18),q,fo=.03);put(tone(68,42,.1,a-3,18),q+.15,fo=.03);q+=1/1.45
pad((60,65,69,72),any_-.05,1.3,-28,.4);sob(E_(17)+.02,-25,820)
for k,(f1,f2) in enumerate(((941,1336),)*3):put(tone(f1,f1,.07,-26,2)+tone(f2,f2,.07,-26,2),S_(18)-.02+k*.13,fo=.02)
siren(wd(18,'amb')+.05,S_(19)-.1,-31)
# won't fit, three times
for k,a in enumerate((fit-.02,th,do+.12)):put(norm(S['clang'],-14+2*k),a-O['clang'],dur=.32,fo=.2);put(tone(140,52,.18,-11,16),a,fo=.05);whoosh(a-.19,-25,.18)
siren(S_(20)-.16,E_(20)+.3,-30);rumble(S_(20)-.16,2.9,-24,40)
T20=S_(20)-.16
for a,i in((T20+.62,0),(T20+1.92,1)):whoosh(a-.18,-21,.22);glass(a,-15);put(tone(180,70,.1,-13,22),a,fo=.03)
a=T20+1.3;whoosh(a-.15,-22,.2);put(tone(260,120,.1,-15,18),a,fo=.03);put(tone(500,1150,.45,-25,3),a+.05,fo=.08)
for k in range(2):bell(m(98),a+.16+k*.14,-25,9,.25)
put(pop,wd(20,'elbow')+.12,fo=.02)
# X-ray
for d,l in((0,-20),(.13,-24),(.24,-20)):buzz(xr-.1+d,.06,l,100)
buzz(xr+.16,.85,-36,100);bell(m(88),xr+.22,-23,5,.5)
put(tone(700,330,.3,-25,5),xr+.42,fo=.08)
for k in range(2):put(tone(330,300,.09,-27,10),wd(22,'really')+.05+k*.32,fo=.03)
put(tone(140,60,.1,-17,20),S_(23)-.12,fo=.03);put(noise(.04,-19,60,2),S_(23)-.12,fo=.02)
for k,n in enumerate((79,84,88)):bell(m(n),S_(23)+.42+k*.06,-22,5,.6)
# mum
sob(S_(24)-.15,-24);sob(wd(24,'cry')+.02,-23,600);put(pop,wd(24,'corr'),fo=.02);sob(E_(24)+.06,-26)
pad((57,60,64),S_(24)-.1,3.7,-33,.6)
for k in range(3):put(tone(420,640,.12,-26,8),wv+.05+k*.3,fo=.04)
bell(m(45),E_(25)+.05,-18,2.4,.9)
# theatre: a heart monitor that knows when to stop
put(pop,S_(26),fo=.02);q=S_(26)+.1
while q<ot-.1:beep(q,-29 if q<S_(29) else -25,1050,.09);q+=.62 if q<S_(29) else .46
for k in range(6):put(noise(.04,-23,40,4),S_(27)-.12+k*.06,fo=.02);put(tone(200+30*k,130,.06,-22,24),S_(27)-.12+k*.06,fo=.02)
stretch(S_(28)+.28,.12,-25,300,340)
put(tone(520,150,.6,-24,2.5),pt,fo=.1)
for k in range(2):put(tone(600+200*k,640+200*k,.05,-25,30),(E_(30)+.32)+(.16 if k==0 else .56),fo=.02)
drum(E_(30)+.75,.85,-22)
whoosh(ot-.1,-21,.24);stretch(ot,.24,-24,260,760);boing(ot+.1,-19,190,.5);put(norm(S['sting'],-21),ot+.05-O['sting'],dur=.6+O['sting'],fo=.3)
for k in range(3):put(tone(1050,1050,.05,-24,3),ot+.35+k*.09,fo=.02)
put(noise(.03,-24,80,2),S_(32)-.15,fo=.01);bell(m(40),E_(32)+.02,-24,2.4,.4)
for a in(S_(33)+.18,lm+.02):put(tone(260,420,.09,-23,16),a,fo=.02);whoosh(a-.05,-28,.16)
bell(m(91),lm+.2,-25,5,.5)
stretch(fx-.3,.3,-21,220,520);boing(fx-.02,-19,210,.4);bell(m(96),fx+.05,-24,6,.4)
# all of them
for k in range(6):put(tone(150+18*k,60,.13,-19,18),al+.02+.075*k,fo=.03);stretch(al+.075*k,.16,-30,260+70*k,640+90*k)
pad((60,64,67,72,76),al+.4,.75,-29,.12)
for k,n in enumerate((84,88,91,96)):bell(m(n),al+.45+k*.05,-21,5,.5)
put(norm(S['door'],-13),op2-.1-O['door'],dur=.75+O['door']);put(tone(100,40,.25,-13,12),op2+.05,fo=.06)
for k in range(2):put(tone(82,46,.1,-18,16),op2+.55+k*.24,fo=.03)
put(tone(330,255,.32,-27,4),E_(38)+.08,fo=.1);bell(m(98),E_(38)+.34,-27,5,.3)
# room tone so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
