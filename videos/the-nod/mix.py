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
tw=wd(12,'twice');jn=wd(18,'jeans');els=wd(40,'else');P44=S_(44)
g=auto([(0,.12),(.5,.2),(.9,.5),(1.65,.5),(1.8,.95),(tw-.12,.95),(tw-.04,0),(S_(16)-.2,0),(S_(16)-.08,1.05),(jn-.12,1.05),(jn-.04,0),(S_(19)-.2,0),(S_(19)-.05,1.0),(E_(22),1.0),(S_(23)-.1,.9),(E_(23),.9),(E_(23)+.12,0),(S_(28)-.25,0),(S_(28)-.1,.55),(E_(28)-.02,.55),(E_(28)+.04,1.0),(E_(28)+.12,1.0),(E_(28)+.2,0),(S_(30)-.25,0),(S_(30)-.1,.95),(E_(31),.95),(E_(31)+.35,0),(63,0)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,.25),(.5,.4),(.9,1),(S_(4),1),(tw-.12,.8),(tw-.04,.0),(S_(16)-.2,0),(S_(16),.8),(S_(17)-.25,.8),(S_(17)-.15,0),(S_(28)-.2,0),(S_(28),.8),(S_(30)-.25,.8),(S_(30)-.15,0),(63,0)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
def nodfx(at,a=-20,hi=79):# every nod in the video gets the same soft thud and chime
    put(tone(150,70,.12,a+4,20),at,fo=.04);bell(m(hi),at+.02,a,5,.7);bell(m(hi+7),at+.09,a-3,5,.7)
def rumble(at,d,a,lp=60):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(lp)/lp,'same');y=np.convolve(y,np.ones(lp)/lp,'same');u=np.arange(len(y))/SR;y*=np.minimum(1,u/.02)*np.exp(-u*2.0)*(1+.5*np.sin(u*23));y/=np.abs(y).max();put(np.stack([y,np.roll(y,300)],1).astype('f')*db(a),at,fo=.3)
def pad(notes,at,d,a,rel=.3):put(organ([m(n) for n in notes],d,a,rel),at,fo=.1)
# the first nod
nodfx(.02,-40);nodfx(wd(0,'bloke')+.22,-22,76);pad((60,64,67,72,76),S_(1)-.15,1.9,-27,.8)
for k,n in enumerate((84,88,91,96)):bell(m(n),S_(1)-.2+k*.05,-27,5,.7)
for k in range(13):whoosh(S_(3)-.02+k*.125,-26,.1)
for k in range(8):put(tone(150,80,.07,-23,28),S_(3)+k*.2,fo=.02)
bell(m(48),S_(4)-.12,-25,2.2,1.4);bell(m(55),S_(4)-.12,-30,2.2,1.4)
for k in range(4):put(tone(380,760,.07,-20,30),S_(5)+k*.26,fo=.02)
whoosh(S_(6)-.05,-19,.55);whoosh(S_(6)+.55,-20,.35);put(norm(S['clang'],-15),E_(6)+.06-O['clang'],dur=.6)
# the rules
pad((60,67,72,76,79),S_(7)-.2,1.25,-23,.5)
for at in(S_(8)-.14,S_(9)-.14):put(tone(120,45,.2,-15,16),at,fo=.05);put(noise(.09,-23,40,3),at,fo=.03)
put(pop*db(-5),S_(10)-.14,fo=.02);put(tone(500,140,.3,-19,8),E_(10)+.03,fo=.05)
# twice
nodfx(S_(11)+.35,-21,76);nodfx(S_(11)+.42,-24,79);bell(m(88),E_(11)+.03,-22,6,.4)
put(tone(900,170,.2,-19,8),tw-.12,fo=.05);put(norm(S['sting'],-15),E_(12)+.0-O['sting'],dur=.55+O['sting'],fo=.3)
for k in range(7):put(tone(88,55,.12,-13 if k%2==0 else -17,16),S_(13)-.25+k*.17+(k%2)*-.03,fo=.04)
sa=wd(14,'salute');whoosh(sa-.06,-19,.18);put(noise(.05,-15,60,3),sa+.17,fo=.02)
sb=wd(15,'salutes');whoosh(sb-.04,-21,.3)
for k,n in enumerate((67,66,65)):bell(m(n-12),E_(15)-.02+k*.13,-22,7,.3)
for k in range(11):put(tone(130,65,.06,-20,30),S_(16)-.1+k*.148,fo=.02)
# the shop
bell(m(76),S_(17)-.17,-22,6,.5);bell(m(72),S_(17)+.05,-22,6,.5)
for k in range(3):put(tone(1050,1050,.06,-29,4),S_(17)+.4+k*.38,fo=.02)
put(norm(S['sting'],-11),E_(18)-.08-O['sting'],dur=.6+O['sting'],fo=.3)
for k in range(8):put(np.sign(tone(1244 if k%2 else 1318,1244 if k%2 else 1318,.055,0,3))*db(-33),jn+.05+k*.06,fo=.01)
for k in range(9):put(noise(.05,-23,50,4),S_(19)+k*.09,fo=.02)
whoosh(S_(19)+.5,-21,.25)
for k in range(3):put(tone(700,500,.05,-23,30),E_(20)-.55+k*.05,fo=.02)
put(tone(300,900,.12,-21,14),E_(20)+.03,fo=.03)
bell(m(72),S_(22)-.1,-22,5,.6);bell(m(79),S_(22)+.0,-22,5,.6)
# loading: crickets
for c in range(3):
    for k in range(4):put(tone(4300,4200,.022,-27,20),E_(23)+.16+c*.27+k*.034,fo=.008)
put(tone(1100,1100,.05,-24,6),E_(23)+.12,fo=.02)
# no-show: big light, wind, lonely piano
put(tone(120,50,.16,-10,18),S_(24)-.2,fo=.04);put(noise(.05,-20,60,3),S_(24)-.2,fo=.02)
def wind(a,b,lv):
    n=int((b-a)*SR);y=rng.normal(size=n);y=np.convolve(y,np.ones(26)/26,'same');u=np.arange(n)/SR;y*=(.55+.45*np.sin(u*2.6-1))*np.minimum(1,u/.3)*np.minimum(1,(b-a-u)/.3);y/=np.abs(y).max();put(np.stack([y,np.roll(y,900)],1).astype('f')*db(lv),a,fo=.02)
wind(S_(24)-.1,S_(28)-.2,-30)
for at,n in((E_(24)+.05,69),(E_(25)+.05,64),(E_(26)+.05,60),(E_(27)+.05,57)):bell(m(n),at,-21,2,1.3)
put(tone(120,50,.16,-13,18),S_(26)-.18,fo=.04)
kv=wd(28,'kev');nodfx(wd(28,'nod')+.06,-32)
for k in range(5):z=-16 if kv+.15+k*.143<E_(28) else 0;whoosh(kv+.15+k*.143,-17+z,.13);put(tone(170,60,.08,-14+z,24),kv+.2+k*.143,fo=.03)
put(tone(500,1500,.3,-23,5),max(E_(28),kv+.17),fo=.06);put(noise(.05,-18,50,4),S_(29)-.17,fo=.02);put(tone(400,170,.4,-20,5),E_(29)-.02,fo=.1)
for k in range(2):put(noise(.06,-18,45,3),S_(30)+.12+k*.38,fo=.02)
nodfx(E_(31)-.05,-24,76)
# hospital: heart monitor and a sad little piano
t0=S_(32)-.3;stop=els-.35;prog=[(57,64,69,72,76),(53,60,65,69,72),(48,55,60,64,67),(55,62,67,71,74)];step=.36;k=0
while t0+k*step<stop:
    c=prog[(k//8)%4];n=[c[0],c[2],c[3],c[4],c[3],c[2],c[3],c[1]][k%8];bell(m(n),t0+k*step,-24 if k%8 else -21,2.0,1.6);k+=1
q=S_(32)-.1
while q<els-.3:put(tone(988,988,.07,-31,2),q,fo=.02);q+=1.19
put(tone(150,190,.55,-25,1),S_(34)+.2,fo=.2)
for w in(wd(35,'blinks')+.2,wd(36,'blink')+.22):put(tone(620,480,.05,-22,30),w,fo=.02);bell(m(88),w+.35,-23,5,.7)
put(noise(.28,-24,9,5),E_(37)+.05,fo=.1);put(noise(.12,-14,26,3),E_(38)+.06,fo=.04);put(tone(300,150,.1,-15,20),E_(38)+.06,fo=.03)
# someone else: thunder, then the grapes
put(noise(.12,-17,22,2),els-.14,fo=.05);rumble(els+.42,2.0,-8);put(norm(S['sting'],-16),E_(40)+.02-O['sting'],dur=.7,fo=.4)
g0=els-.12+.38;tf=.47
for k in range(17):put(tone(520+37*(k%5),240,.05,-17-(k%4),34),g0+tf+.012*k,fo=.02)
for k in range(9):put(tone(600+37*(k%5),280,.04,-23,38),g0+tf+.42+.02*k,fo=.02)
# out of the door
for k in range(6):put(noise(.05,-23,45,8),S_(41)-.1+k*.42,fo=.02);put(tone(110,60,.06,-19,30),S_(41)-.1+k*.42,fo=.02)
wind(S_(41)-.1,S_(43)-.25,-34);put(norm(S['door'],-21),S_(42)-.15-O['door'],dur=.8,fo=.4)
nd=wd(43,'nods');put(tone(62,55,1.6,-19,.7),S_(43)-.3,fo=.4);bell(m(43),nd+.4,-15,1.6,1.8);bell(m(49),nd+.4,-20,1.6,1.8)
# holding it in: heartbeat speeding up, strings of tension
q=S_(44)-.5;st=.5
while q<E_(45)+.25:
    if not(S_(45)-.45<q<E_(45)-.3) or True:h=-7 if any(S_(p)-.05<q<E_(p) for p in(44,45)) else 0;put(tone(85,48,.13,-13+h,14),q,fo=.04);put(tone(75,44,.1,-17+h,16),q+.13,fo=.04)
    q+=st;st=max(.32,st*.93)
u=np.arange(int((E_(45)+.3-S_(44)+.5)*SR))/SR;y=sum(np.sin(2*np.pi*(f*(1+.012*u))*u+h) for h,f in enumerate((233,247,466,494)))*np.minimum(1,u/1.5)*(.7+.3*np.sin(2*np.pi*11*u));y/=np.abs(y).max();put(np.stack([y,y],1).astype('f')*db(-36),S_(44)-.5,fo=.03)
whoosh(62.3,-17,.35);nodfx(62.62,-14);put(tone(110,45,.3,-9,10),62.62,fo=.08)
# room tone for the church so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
