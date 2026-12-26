import json,subprocess,numpy as np,soundfile as sf
SR=44100;N=int(63*SR);A='audio/';TL=json.load(open('timeline.json'));P=TL['phrases'];W=TL['words']
def load(f,ch=2):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar',str(SR),'-ac',str(ch),'t.wav'],check=True);x,_=sf.read('t.wav',dtype='float32');return x
db=lambda d:10**(d/20)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def norm(x,peak):return x*db(peak)/np.abs(x).max()
vo,_=sf.read('vo.wav',dtype='float32');vo=vo*db(-17-rms(vo[np.abs(vo)>.01]));vo=np.stack([vo,vo],1)
mus=load(A+'music.mp3');print('music rms by 8s',[round(rms(mus[i*8*SR:(i+1)*8*SR]),1) for i in range(8)]);mus=mus[:N];mus=mus*db(-20-rms(mus))
t=np.arange(N)/SR
# smooth automation (breakpoints t,gain)
wd=lambda p,s:next(w['s'] for w in W if w['p']==p and s in w['w'].lower())
tap=wd(32,'taps');and_=wd(23,'and')
def auto(pts):return np.interp(t,[a for a,_ in pts],[b for _,b in pts])
g=auto([(0,.9),(5.15,.9),(5.25,.12),(6.0,.12),(6.2,1),(25.6,1),(25.68,0),(28.0,0),(28.1,.95),(41.55,.95),(41.65,.35),(41.9,.35),(42.1,1.1),(48.1,1),(48.18,.12),(49.7,.12),(49.85,1),(54.3,.9),(tap-.2,.45),(tap-.12,0),(56.5,0),(56.62,1),(60.75,1),(60.85,0),(63,0)])
env=np.convolve(np.abs(vo[:,0]),np.ones(4410)/4410,'same');duck=1-.72*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(6615)/6615,'same')
out=vo+mus*(g*duck)[:,None]*db(-2.5)
amb=load(A+'amb.mp3');k=int(np.ceil(N/len(amb)));amb=np.tile(amb,(k,1))[:N];out+=amb*db(-37-rms(amb))
def put(x,at,gain=0,dur=None,fo=.15):
    x=x.copy()
    if dur:x=x[:int(dur*SR)]
    n=min(int(fo*SR),len(x));x[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(at*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];out[i:i+len(x)]+=x*db(gain)
def onset(x,th=.25):return np.argmax(np.abs(x).max(1)>th*np.abs(x).max())/SR
S={k:load(A+k+'.mp3') for k in['clang','water','door','sting','wipe']};O={k:onset(v) for k,v in S.items()};print('onsets',O)
put(norm(S['sting'],-9),P[3]['s']-.08-O['sting']);put(norm(S['sting'],-9),P[26]['s']-.06-O['sting'],dur=1.0+O['sting'],fo=.4);put(norm(S['sting'],-13),tap+.1-O['sting'],dur=.9+O['sting'],fo=.5)
for at,gn in[(P[4]['s']+.2,-16),(P[5]['s']+.05,-17),(21.27,-9),(P[31]['s']+.45,-15)]:put(norm(S['clang'],gn),at-O['clang'])
put(norm(S['water'],-13),P[17]['s']-.16,dur=1.95,fo=.25);put(norm(S['wipe'],-13),P[13]['s']-.15,dur=1.5)
put(norm(S['door'],-13),P[23]['s']+.15-O['door'],dur=1.2,fo=.4);put(norm(S['door'],-10),and_-.02-O['door'],dur=1.9,fo=.5)
def tone(f0,f1,d,a,dec):
    u=np.arange(int(d*SR))/SR;f=f0+(f1-f0)*u/d;y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*dec);n=60;y[:n]*=np.linspace(0,1,n);return np.stack([y,y],1).astype('f')*db(a)
pop=tone(420,900,.09,-15,28)
for at in[wd(1,'two'),wd(2,'five'),P[6]['s']+.2,wd(16,'half'),P[27]['e']+.03,wd(29,'three')]:put(pop,at,fo=.02)
for i in range(2):put(tone(150,70,.16,-7,24),tap+.05+i/3,fo=.03)
# tape-stop on the "boss" freeze; soft flutter as the moustache falls
x=mus[int(25.0*SR):int(25.7*SR)];idx=np.cumsum(np.linspace(1,.0,int(.55*SR)));idx=idx[idx<len(x)-1].astype(int);put(x[idx],25.66,-3,fo=.2)
put(tone(900,260,.42,-19,3),P[35]['s']+.12,fo=.15)
out=np.tanh(out*1.0);sf.write('mix_raw.wav',out,SR)
r=subprocess.run(['ffmpeg','-i','mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;m=json.loads(r[r.rindex('{'):]);print(m['input_i'],m['input_tp'],m['input_lra'])
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af',f"volume={-14-float(m['input_i'])}dB,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000",'-t','63','mix.wav'],check=True)
# speech vs bed separation during phrases
bed=out-vo;d=[rms(vo[int(p['s']*SR):int(p['e']*SR)])-rms(bed[int(p['s']*SR):int(p['e']*SR)]) for p in P];print('voice above bed dB: min %.1f median %.1f'%(min(d),np.median(d)),'lowest phrase',int(np.argmin(d)))
