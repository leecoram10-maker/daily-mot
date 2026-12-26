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
g=auto([(0,.95),(S_(4)-.2,.95),(S_(4)-.1,.0),(S_(5)-.3,0),(S_(5)-.15,1),(S_(6)-.2,1),(S_(6)-.1,.0),(S_(7)+.3,0),(S_(7)+.75,1),(S_(15)-.3,1),(S_(15),.45),(S_(16)-.3,.45),(S_(16)-.1,1),(S_(20)-.12,1),(S_(20)-.05,0),(S_(21)+.1,0),(S_(21)+.5,.9),(S_(24)-.15,.9),(S_(24)-.05,.1),(S_(25)-.3,.0),(S_(30)-.1,0),(S_(30),0),(63,0)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');amb=np.tile(amb,(int(np.ceil(N/len(amb))),1))[:N];ga=auto([(0,1),(S_(15)-.25,1),(S_(15)-.15,.15),(S_(16)-.25,.15),(S_(16)-.15,1),(S_(17)-.2,1),(S_(17)-.1,.2),(S_(20)-.1,.2),(S_(20),.6),(S_(22)-.2,.6),(S_(22)-.1,.1),(S_(25)-.2,.0),(63,0)]);out+=amb*db(-37-rms(amb))*ga[:,None]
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
pop=tone(420,900,.09,-15,28)
for at in[wd(0,'two'),wd(0,'dave'),wd(1,'not'),S_(10)+.3,S_(11)+.3,wd(17,'new'),wd(22,'calls'),E_(34)+.05]:put(pop,at,fo=.02)
# MISTAKE stamp and passport stamp
for at in[wd(4,'chance'),S_(24)+.03]:put(tone(130,45,.35,-13,13),at-.03,fo=.05);put(noise(.12,-22,45),at-.03,fo=.03)
put(norm(S['sting'],-12),S_(1)+.1-O['sting'],dur=.8+O['sting'],fo=.4);put(norm(S['sting'],-10),E_(20)+.02-O['sting'],dur=1.0+O['sting'],fo=.5);put(norm(S['sting'],-9),E_(42)+.1-O['sting'],fo=.5)
def whoosh(at,a,d=.22):
    y=rng.normal(size=int(d*SR));y=np.convolve(y,np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,len(y)))**2;y=y/np.abs(y).max()*db(a);put(np.stack([y,y],1).astype('f'),at,fo=.02)
whoosh(S_(7)-.2+.46,-10);put(tone(1500,900,.05,-14,50),S_(7)-.2+.62,fo=.02);whoosh(S_(8)-.16+.06,-12);
put(norm(S['clang'],-15),S_(12)+.55-O['clang']);put(norm(S['clang'],-19),S_(16)+.4-O['clang'])
put(tone(1900,1300,.05,-17,55),S_(15)+.1,fo=.02)# magnet click
put(norm(S['door'],-12),S_(19)-.18-O['door'],dur=1.0,fo=.4)
# bag drop when Kev appears again; camera shutter + flash
put(tone(110,50,.22,-8,18),S_(21)-.12+.55,fo=.05);put(noise(.1,-20,35,20),S_(21)-.12+.55,fo=.03)
sh=S_(24)-.13;put(noise(.05,-12,70,3),sh,fo=.02);put(noise(.07,-14,60,3),sh+.09,fo=.02)
# wedding organ: "Here comes the bride" opening rhythm on one chord family, then cut dead on "Enough"
c0=S_(25)-.28;C4=261.63;seq=[(C4,.0,.42),(C4*4/3,.42,.3),(C4*4/3,.72,.14),(C4*4/3,.86,.62)]
for f,s,d in seq:put(organ([f,f*5/4 if f!=C4 else f*2,f/2],d+.18,-13,.16),c0+s,fo=.03)
put(organ([C4*2/3,C4,C4*4/3,C4*5/3],S_(30)-.15-(c0+1.55),-21,.06),c0+1.5,fo=.05)
put(tone(500,60,.3,-9,7),S_(30)-.16,fo=.05)
# protein shaker hits the church floor
d0=S_(35)-.18+1.0;
for k,a in((0,-6),(.17,-12),(.28,-18)):put(tone(320,170,.1,a,32),d0+k,fo=.03);put(noise(.06,a-6,60,4),d0+k,fo=.02)
# soft sad pad under the apology
put(organ([110,220,261.63,329.63],S_(40)-S_(36)+.5,-29,.9),S_(36)-.1,fo=.6)
put(organ([98,196,246.94,293.66],1.5,-29,.8),S_(40)+.0,fo=.6)
# room tone for the church so it is never dead silent
rt=rng.normal(size=N);rt=np.convolve(rt,np.ones(90)/90,'same');rt=rt/np.sqrt((rt**2).mean())*db(-56);out+=np.stack([rt,rt],1).astype('f')
out=np.tanh(out);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest',[(i,round(d[i],1)) for i in np.argsort(d)[:4]])
