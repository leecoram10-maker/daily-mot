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
no=wd(4,'not');sc=wd(5,'school');pn=wd(7,'pen');bc=wd(10,'become');toe=wd(12,'toe');cu=wd(12,'cut');sh=wd(16,'shave');brw=wd(18,'eyebrows');gn=wd(19,'gained');lb=wd(19,'pound');ct=wd(21,'cat')
g=auto([(0,.12),(.5,.2),(.9,.5),(A2:=S_(2)-.2,.6),(S_(3)-.3,.9),(S_(3)-.2,0),(no-.1,0),(no+.02,1.0),(S_(5)-.25,1.0),(S_(5)-.15,0),(S_(6)-.25,0),(S_(6)-.1,.8),(S_(7)-.25,.8),(S_(7)-.15,0),(S_(8)-.25,0),(S_(8)-.1,.95),(E_(9)+.2,.95),(E_(9)+.35,0),(S_(11)-.25,0),(S_(11)-.12,1.0),(S_(14)-.3,1.0),(S_(14)-.2,0),(S_(15)-.25,0),(S_(15)-.12,1.05),(S_(18)-.3,1.05),(S_(18)-.2,.55),(E_(18),.55),(E_(18)+.1,0),(S_(22)-.2,0),(S_(22)-.05,.5),(E_(22)+.4,.6),(S_(23)-.25,0),(S_(24)-.25,0),(S_(24)-.12,1.0),(S_(26)-.25,1.0),(S_(26)-.1,0),(S_(33)-.25,0),(S_(33)-.05,.8),(E_(33)+.1,.8),(E_(33)+.2,0),(S_(34)-.25,0),(S_(34)-.1,.85),(E_(34)+.1,.85),(E_(34)+.2,0),(E_(35)+.2,0),(E_(35)+.35,.5),(62.7,.6),(63,.2)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.25),(.5,.4),(.9,1),(S_(5)-.25,1),(S_(5)-.15,0),(S_(6)-.25,0),(S_(6)-.1,1),(S_(7)-.2,1),(S_(7)-.1,0),(S_(8)-.25,0),(S_(8)-.1,1),(S_(10)-.25,1),(S_(10)-.15,0),(S_(24)-.25,0),(S_(24)-.1,1),(E_(24),1),(S_(25),.3),(S_(29)-.3,.3),(S_(29)-.1,0),(S_(30)-.2,0),(S_(30),.3),(S_(33),.6),(63,.4)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
# panic
for k in range(2):whoosh(S_(1)+.28+k*.1,-24,.2)
put(tone(700,380,.22,-22,8),E_(1)+.02,fo=.05)
for k in range(8):put(tone(500+60*(k%4),800+60*(k%4),.06,-23 if S_(2)+.05+k*.155<E_(2) else -19,28),S_(2)+.05+k*.155,fo=.02)
whoosh(S_(3)-.32,-15,.34);put(tone(300,900,.25,-22,6),S_(3)-.3,fo=.05)
put(tone(980,1400,.4,-27,3),E_(3)+.03,fo=.1)
boing(no-.02,-17);put(tone(140,55,.16,-13,18),no,fo=.04)
# school photo
put(noise(.05,-14,60,2),S_(5)-.2,fo=.02);put(noise(.1,-15,30,3),sc+.1,fo=.03);bell(m(84),sc+.12,-22,5,.6)
for k,n in enumerate((72,76,79)):bell(m(n),E_(5)+.05+k*.07,-24,5,.6)
# in pen
for k in range(7):put(noise(.07,-27,26,5),S_(6)+.02+k*.15,fo=.02)
put(noise(.12,-17,22,2),pn+.02,fo=.05);rumble(pn+.3,1.0,-9);put(norm(S['sting'],-17),E_(7)+.02-O['sting'],dur=.55+O['sting'],fo=.3)
put(tone(160,70,.12,-15,20),S_(8)-.02,fo=.04);bell(m(48),E_(9)+.05,-20,3,.6)
# your own lie
for k in range(4):put(tone(1000,1000,.04,-27,8),S_(10)+.05+k*.42,fo=.02)
pad((60,64,67,72,76),bc-.05,1.9,-30,.6);whoosh(bc-.15,-20,.35)
for k,n in enumerate((84,88,91,96)):bell(m(n),E_(10)+.04+k*.06,-22,5,.6)
# monday
TT=[cu,toe,toe+.33,E_(12)]
for k,a in enumerate(TT):snip(a,-19 if a<E_(12)-.02 else -14);ping(a+.04,-25 if a<E_(12)-.02 else -19,2100+260*k)
for k in range(3):ping(E_(12)+.4+k*.15,-18,2900-330*k)
put(tone(130,60,.14,-15,18),S_(13)+.2,fo=.04)
for k in range(3):beep(E_(13)+.06+k*.14,-23)
beep(S_(14)-.12,-20,980,.16)
for k,n in enumerate((64,63,62,61)):bell(m(n-12),E_(14)+.02+k*.13,-19,7,.3)
# tuesday
buzz(S_(15)+.36,sh-S_(15)-.4,-24);buzz(sh-.02,.95,-27);
for k in range(6):put(noise(.05,-26,40,8),sh+.1+k*.13,fo=.02)
meow(S_(17)-.42,-17,.36);buzz(S_(17)-.55,.2,-24)
for k,a in enumerate((brw,brw+.44)):buzz(a-.14,.3,-27,140);put(tone(900,300,.12,-22,12),a+.05,fo=.03)
for k in range(2):put(tone(620,480,.05,-20,30),E_(18)+.25+k*.4,fo=.02)
beep(gn-.03,-19,620,.2)
put(norm(S['sting'],-14),E_(19)-.05-O['sting'],dur=.5+O['sting'],fo=.3)
put(tone(600,250,.35,-22,5),S_(20)+.15,fo=.08)
meow(E_(21)+.03,-14,.44)
whoosh(S_(22)+.5,-27,.4);put(tone(130,65,.1,-17,22),E_(22)+.12,fo=.03);meow(E_(22)+.2,-19,.3,430,620)
beep(S_(23)-.12,-21,620,.16);bell(m(50),E_(23)+.05,-18,2.4,1.0);bell(m(49),E_(23)+.4,-18,2.4,1.0)
# thursday
bell(m(43),S_(24)-.2,-17,1.8,1.4)
for k in range(3):whoosh(S_(24)-.05+k*.07,-24,.2)
for k in range(8):put(tone(130,65,.06,-22,30),S_(25)-.05+k*.34,fo=.02)
wind(S_(25)-.1,S_(26)-.2,-36,6)
bell(m(88),wd(25,'towel')+.45,-21,5,.6);bell(m(95),wd(25,'towel')+.5,-24,5,.6)
put(tone(120,50,.16,-13,18),wd(26,'on')-.02,fo=.04);put(noise(.07,-20,40,3),wd(26,'on'),fo=.02)
q=E_(26)+.15
while q<S_(29)-.12:beep(q,-32,1300+300*(int(q*13)%3),.03);q+=.077
o=wd(27,'out');whoosh(S_(27)-.35,-21,.45);wind(o,S_(28)-.02,-28,9);wind(S_(28)-.1,S_(28)+1.35,-23,8)
n=int(1.1*SR);u=np.arange(n)/SR;f=np.interp(u,[0,1.1],[620,180])*(1+.08*np.sin(2*np.pi*22*u));y=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+np.sin(2*np.pi*np.cumsum(f)/SR);y*=(.6+.4*np.sin(2*np.pi*27*u))*np.minimum(1,u/.05)*np.minimum(1,(1.1-u)/.2);put(np.stack([y,y],1).astype('f')*db(-27),S_(28)+.3,fo=.05)
drum(E_(28)+.05,S_(29)-E_(28)-.35,-19)
put(tone(110,42,.3,-13,12),S_(29)-.32,fo=.1);put(tone(62,55,1.3,-27,.8),S_(29)-.05,fo=.3)
# the dumbbell
ld=E_(29)+.12+.32+.503;put(norm(S['clang'],-7),ld-O['clang'],dur=.65);put(tone(95,40,.22,-9,14),ld,fo=.05);put(norm(S['clang'],-19),ld+.22-O['clang'],dur=.3)
wind(S_(30)-.1,E_(30)+.25,-38)
put(tone(140,65,.1,-18,22),S_(31)+.05,fo=.03)
for k in range(4):put(pop*db(-3),S_(32)+.18+k*.2,fo=.02)
whoosh(S_(33)-.1,-21,.3);put(noise(.05,-22,45,3),S_(33)+.42,fo=.02)
for k,n in enumerate((60,64,67)):bell(m(n),E_(33)+.02+k*.05,-24,5,.5)
put(pop,E_(33)+.3,fo=.02);put(tone(160,60,.14,-14,18),E_(33)+.6,fo=.04)
put(noise(.03,-15,80,2),E_(34)+.03,fo=.01)
# six foot: a very long pause
for k in range(3):put(tone(620,500,.05,-22,30),E_(34)+.3+k*.22,fo=.02)
n=int(.55*SR);u=np.arange(n)/SR;y=np.sin(2*np.pi*(330*u+260*u*u)+3*np.sin(2*np.pi*31*u))*np.sin(np.linspace(0,np.pi,n));put(np.stack([y,y],1).astype('f')*db(-21),E_(34)+1.1,fo=.05)
bell(m(91),E_(34)+1.32,-22,5,.4)
for k in range(3):put(tone(85,48,.12,-15,14),E_(34)+.95+k*.27,fo=.04)
bell(m(48),E_(35)+.06,-18,2.4,1.2);put(noise(.03,-13,80,2),62.5,fo=.01);bell(m(96),62.55,-20,5,.4)
# room tone for the church so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
