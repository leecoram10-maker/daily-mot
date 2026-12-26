"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.03; END_LAST=61.45; TOTAL=63.0; SR=44100
P=[(.13,1.44,.35,"You're alone in the gym."),(2.22,3.13,.35,"So you flex."),(3.64,4.13,.2,"Just one."),(4.63,5.26,.25,"In the mirror."),(5.71,7.70,.55,"You look unbelievable."),
(8.37,9.43,.35,"The door opens."),(9.85,11.49,.3,"You can't put your arm down now."),(11.90,12.94,.25,"That's a confession."),(13.36,15.31,.2,"So you leave it up there, and you go,"),(15.64,16.22,.5,"Ow."),
(16.66,17.28,.25,"You alright, mate?"),(17.78,18.63,.45,"It's stuck."),(19.15,20.26,.4,"He puts his bag down."),(20.78,21.45,.5,"I'm a doctor."),(21.95,22.80,.5,"Of course he is."),
(23.29,24.52,.25,"He tries to straighten it."),(24.87,26.23,.45,"You flex harder."),(26.64,28.88,.4,"He's never felt anything like it."),(29.30,30.41,.3,"He calls an ambulance."),(30.74,32.12,.4,"You won't fit through the doors."),
(32.52,34.94,.55,"You go to hospital with your elbow out the window."),(35.37,36.23,.3,"They do an X-ray."),(36.66,38.26,.35,"It's a really good X-ray."),(38.71,39.72,.55,"You ask for a copy."),
(40.16,42.05,.35,"Your mum's in the corridor, crying."),(42.50,44.12,.7,"Will he ever wave normally?"),(44.59,46.73,.3,"Six hours later, you're in theatre."),(47.08,48.12,.2,"Six surgeons."),(48.41,49.02,.5,"One arm."),
(49.54,50.53,.3,"You could stop this."),(50.98,52.18,1.5,"You could just put it down."),(54.24,55.25,.7,"You flex the other one."),(55.79,57.02,.3,"The surgeons go quiet."),(57.45,58.30,.35,"They look at your arm."),(58.74,59.54,.5,"They look at the mirror."),
(59.99,61.50,.6,"One of them has a little flex."),(62.00,63.10,.75,"Then all of them."),(63.59,64.61,.45,"The door opens."),(64.97,65.60,0,"Ow.")]
TX=[p[3] for p in P]; P=[p[:3] for p in P]
# word timings: split each phrase by syllables, then slide every boundary to the quietest nearby spot
import re
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same')
SY={'unbelievable':5,'confession.':3,'ambulance.':3,'hospital':3,'theatre.':2,'x-ray.':2,'normally?':3,"you're":1,'alone':2,'mirror.':2,'opens.':2,'ever':2,'anything':3,'never':2,'really':2,'copy.':2,'corridor,':3,'crying.':2,'later,':2,'hours':1,'surgeons':2,'surgeons.':2,'other':2,'quiet.':2,'little':2,'doctor.':2,'elbow':2,'window.':2,'harder.':2,'alright,':2,'straighten':2,'unbelievable.':5}
words=[]
for (s,e,_g),tx in zip(P,TX):
    ws=tx.split(); wt=np.array([SY.get(w.lower(),1)*.8+.055*len(re.sub('[^a-zA-Z]','',w)) for w in ws]); c=np.concatenate([[0],np.cumsum(wt)/wt.sum()]); b=[s]
    for k in range(1,len(ws)):
        m=s+c[k]*(e-s); q=np.arange(max(int((b[-1]+.07)*100),int((m-.16)*100)),max(int((b[-1]+.07)*100)+1,min(int((m+.16)*100),int((e-.06*(len(ws)-k))*100)))); cost=en[q]/en[int(s*100):int(e*100)].max()+1.6*(np.abs(q/100-m)/.16)**2*.25; b.append(q[np.argmin(cost)]/100)
    b.append(e); words+=[(w,b[k],b[k+1]-.02) for k,w in enumerate(ws)]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar',str(SR),'-ac','1','b44.wav'],check=True)
a,_=sf.read('b44.wav',dtype='float32')
pre,post=.05,.10
sp=sum((e-s) for s,e,_ in P)/R; g=sum(x[2] for x in P); k=(END_LAST-.06-sp)/g
print('speech %.2f gaps %.2f gap scale %.3f'%(sp,g,k))
out=np.zeros(int(TOTAL*SR),'f'); t=.06; ph=[]
for i,(s,e,gap) in enumerate(P):
    lo=P[i-1][1] if i else 0; s0=max(0,s-pre,(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
    x=a[int(s0*SR):int(e0*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    sf.write('seg.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','seg.wav','-af',f'atempo={R}','seg2.wav'],check=True)
    y,_=sf.read('seg2.wav',dtype='float32'); st=max(0,int((t-(s-s0)/R)*SR)); n=min(len(y),len(out)-st); out[st:st+n]+=y[:n]
    ph.append(dict(s=t,e=t+(e-s)/R,src=s)); t+=(e-s)/R+gap*k
sf.write('vo.wav',out,SR)
wo=[];seen=set()
for w,s,e in words:
    i=max([j for j in range(len(P)) if P[j][0]<=s+.02] or [0]); f=lambda q:ph[i]['s']+(q-P[i][0])/R
    st=ph[i]['s'] if i not in seen else f(s); seen.add(i)
    wo.append(dict(w=w,s=round(max(st,ph[i]['s']-.03),3),e=round(min(max(f(e),st+.06),ph[i]['e']+.12),3),p=i))
assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
