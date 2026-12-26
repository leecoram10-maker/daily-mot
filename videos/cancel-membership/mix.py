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
sil=wd(16,'silent');dim=wd(21,'dims')
g=auto([(0,.95),(S_(11)+.35,.95),(S_(11)+.5,0),(S_(12)-.3,0),(S_(12)-.15,1),(sil-.36,1),(sil-.28,0),(S_(18)-.2,0),(S_(18)-.0,.95),(dim,.95),(dim+.6,0),(S_(35)-.35,0),(S_(35)-.1,1.05),(wd(37,'phone')-.32,1.05),(wd(37,'phone')-.24,0),(63,0)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,0),(S_(12)-.2,0),(S_(12)-.1,1),(sil-.36,1),(sil-.28,0),(S_(18)-.2,0),(S_(18),.6),(dim,.6),(dim+.6,.0),(63,0)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
pop=tone(420,900,.09,-16,28);phn=wd(37,'phone')-.2
for at in[wd(0,'eight'),wd(2,'feel'),wd(5,'button')-.05,wd(6,'button')-.05,wd(9,'400'),wd(19,'has'),wd(20,'bills'),wd(20,'witness'),P[38]['e']-.6]:put(pop,at,fo=.02)
def whoosh(at,a,d=.22):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,len(y)))**2;y=y/np.abs(y).max()*db(a);put(np.stack([y,y],1).astype('f'),at,fo=.02)
def bell(f,at,a,dec=3.2,d=1.2):
    n=int(d*SR);u=np.arange(n)/SR;y=sum(w*np.sin(2*np.pi*f*h*u)*np.exp(-u*dec*(1+.6*i)) for i,(h,w) in enumerate(((1,1),(2,.45),(3,.18),(4.02,.1))));y[:90]*=np.linspace(0,1,90);y=y/np.abs(y).max()*db(a);z=y.copy()
    for dl,gg in((.083,.22),(.171,.14)):k=int(dl*SR);z[k:]+=gg*y[:-k]
    put(np.stack([z,np.roll(z,40)],1).astype('f'),at,fo=.2)
# till, notes out of the window
bell(1568,wd(1,'still'),-20,9,.5);bell(2093,wd(1,'still')+.09,-19,8,.5)
for k in range(6):whoosh(S_(2)+.1+k*.28,-23,.2)
whoosh(S_(3)-.02,-14,.35)
for p in(5,6):put(tone(1500,900,.05,-15,50),wd(p,'join')+.1,fo=.02)
for k in range(5):whoosh(S_(7)-.1+k*.2,-20,.13)
put(noise(.5,-31,3,3),S_(7)+.75,fo=.2)
# dial tones, scanner
for k,f in enumerate((697,852,770)):put(tone(f,f,.08,-22,2),S_(8)+.05+k*.12,fo=.02);put(tone(f*1.7,f*1.7,.08,-24,2),S_(8)+.05+k*.12,fo=.02)
bz=wd(11,'doesn')+.1;put(tone(1200,1200,.07,-19,3),S_(11)-.08,fo=.02);put(tone(1200,1200,.07,-19,3),S_(11)+.1,fo=.02)
for k in(0,.17):put(np.sign(tone(165,165,.12,0,1))*db(-23),bz+k,fo=.02)
put(norm(S['sting'],-13),S_(13)-.12-O['sting'],dur=.5+O['sting'],fo=.3)
# record scratch as the gym stops, then the dumbbell
whoosh(sil-.3,-17,.16);put(tone(900,180,.16,-21,9),sil-.28,fo=.04)
dr=wd(17,'drops')+.34;put(norm(S['clang'],-8),dr+.0-O['clang']);put(tone(95,40,.3,-12,13),dr,fo=.05);put(norm(S['clang'],-22),dr+.25-O['clang'],dur=.3)
whoosh(S_(18)+.3,-18,.25)
for k in range(9):whoosh(S_(19)+.2+k*.12,-23,.1)
put(norm(S['clang'],-24),wd(20,'witness')-O['clang'],dur=.5)
# lights: clunk, then a sad little piano for the break-up
put(tone(140,60,.14,-11,22),dim+.05,fo=.04);put(tone(1500,700,.04,-19,60),S_(22)-.02,fo=.02)
for p in(23,24):put(noise(.05,-17,70,3),S_(p)-.14,fo=.02);put(noise(.07,-19,60,3),S_(p)-.05,fo=.02)
m=lambda n:440*2**((n-69)/12)
t0=S_(22)-.1;stop=S_(30)-.25;prog=[(57,64,69,72,76),(53,60,65,69,72),(48,55,60,64,67),(55,62,67,71,74)];step=.36;k=0
while t0+k*step<stop:
    c=prog[(k//8)%4];n=[c[0],c[2],c[3],c[4],c[3],c[2],c[3],c[1]][k%8];at=t0+k*step;bell(m(n),at,-23 if k%8 else -20,2.0,1.6);k+=1
# the sofa date: warm swell and a twinkle
put(organ([m(60),m(64),m(67),m(71)],P[30]['e']-S_(30)+.55,-25,.3),S_(30)-.18,fo=.3)
for k,n in enumerate((84,88,91,95,96)):bell(m(n),S_(30)-.15+k*.08,-23,5,.6)
whoosh(S_(31)+.2,-17,.4);bell(m(72),S_(32)+.05,-22,3);bell(m(76),S_(32)+.05,-22,3)
for k in range(5):put(noise(.07,-26,20,3),S_(33)+.02+k*.13,fo=.03)
put(norm(S['door'],-19),S_(35)-.2-O['door'],dur=.8,fo=.4)
put(organ([m(60),m(64),m(67),m(72),m(76)],phn-S_(36)+.1,-25,.05),S_(36)-.1,fo=.04)
for k,n in enumerate((79,84,88,91)):bell(m(n),S_(36)+.05+k*.07,-19,4,.8)
# phone buzz
for q in(0,.32):put(np.sign(tone(152,152,.24,0,.1))*db(-27)+tone(76,76,.24,-20,.1),phn+q,fo=.03)
for k,n in enumerate((72,76,79,84)):bell(m(n),S_(38)-.1+k*.09,-19,4,.9)
put(np.sign(tone(152,152,.24,0,.1))*db(-23)+tone(76,76,.24,-15,.1),P[38]['e']-.6,fo=.03)
put(norm(S['sting'],-9),E_(39)+.05-O['sting'],fo=.5)
# room tone for the church so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
