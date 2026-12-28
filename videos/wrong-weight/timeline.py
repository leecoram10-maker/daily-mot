"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.06; END_LAST=60.45; TOTAL=63.0; SR=44100
P=[(.09,1.46,.3,"You bench the 24s."),(1.97,2.62,.3,"Every week."),(3.15,4.07,.5,"The 24s."),(4.62,6.79,.5,"Today, someone's got the 24s."),(7.25,7.96,.45,"You could wait."),(8.37,9.99,.4,"You pick up the 34s."),(10.39,11.71,.5,"You knew straight away."),(12.15,13.13,.3,"You could put them back."),(13.60,14.43,.25,"But there's a bloke."),(14.73,15.62,.25,"On the next bench."),(15.92,16.67,.6,"Watching."),
(17.11,18.67,.35,"He nods at the 34s."),(19.05,19.64,.55,"Go on then."),(20.04,21.32,.5,"So now you live here."),(21.81,22.47,.35,"You sit down."),(22.88,23.95,.35,"You fix your laces."),(24.37,25.0,.5,"They're velcro."),(25.43,27.54,.5,"You do a stretch you've just invented."),(27.97,29.33,.55,"He takes his headphones out."),(29.73,30.49,.3,"You lie back."),(30.87,31.56,.2,"You get them up."),(31.84,32.36,.4,"Somehow."),(32.81,33.48,.45,"One."),
(33.78,36.40,.5,"That was the warm-up, the set, and the cool-down."),(36.84,37.57,.3,"He leans in."),(37.94,38.64,.2,"Easy, that."),(38.93,39.99,.45,"Loads more in you."),(40.34,42.02,.5,"There is nothing in you."),(42.46,43.55,.55,"You go down for two."),(44.0,45.36,.45,"Two doesn't come back."),(45.70,47.04,.5,"Your left arm's gone home."),(47.43,48.32,.75,"You make a noise."),(48.64,50.41,.45,"A woman on the treadmill looks round."),
(50.76,51.97,.3,"He grabs your elbows."),(52.25,53.0,.15,"All you, mate!"),(53.20,53.86,.45,"All you!"),(54.17,56.1,.6,"It has never been less you."),(56.55,57.22,.3,"You sit up."),(57.57,58.94,.45,"You can't feel your face."),(59.30,59.86,.2,"Yeah."),(60.07,60.83,.5,"Bit light today."),(61.18,61.91,.45,"You done with them, then?"),(62.35,63.72,.4,"He takes the 34s."),(64.10,65.52,.6,"He does lateral raises."),(65.92,68.14,.35,"Then the lad with the 24s walks over."),(68.55,69.19,1.7,"You want these, mate?"),(70.88,71.36,.3,"Nah."),(71.66,72.24,0,"Too light.")]
TX=[p[3] for p in P]; P=[p[:3] for p in P]
# word timings: split each phrase by syllables, then slide every boundary to the quietest nearby spot
import re
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same')
ST=[[float(x) for x in g.split()] for g in """.08 .24 .56 .76|2 2.24|3.12 3.28|4.76 5.44 5.787 5.92 6|7.28 7.44 7.6|8.4 8.64 8.88 9.04 9.2|10.53 10.64 10.96 11.36|12.16 12.32 12.48 12.64 12.8|13.6 13.72 13.88 14|14.76 14.84 14.96 15.2|16.08|17.12 17.32 17.64 17.76 17.92|19.16 19.28 19.48|20.16 20.56 20.72 20.88 21.16|21.84 22 22.32|22.96 23.16 23.32 23.44|24.39 24.56|25.52 25.64 25.76 25.92 26.36 26.72 26.96|28.05 28.2 28.4 28.6 29.04|29.76 29.92 30.16|30.92 31.04 31.2 31.4|32.04|32.96|33.89 34 34.12 34.24 34.84 34.96 35.64 35.8 35.92|36.88 37.04 37.36|37.99 38.56|39.04 39.44 39.68 39.84|40.52 40.64 41.04 41.68 41.84|42.52 42.64 42.8 43.12 43.28|44.08 44.48 44.8 45.04|45.81 45.96 46.16 46.48 46.8|47.48 47.6 47.76 47.84|48.68 48.8 49.04 49.16 49.28 49.76 50.2|50.86 50.96 51.32 51.44|52.46 52.56 52.72|53.28 53.6|54.24 54.56 54.8 55.32 55.52 55.92|56.64 56.8 57.04|57.6 57.84 58.16 58.32 58.56|59.36|60.12 60.24 60.48|61.27 61.36 61.48 61.6 61.787|62.46 62.64 62.84 62.96|64.22 64.36 64.56 64.96|66 66.2 66.32 66.56 66.68 66.8 67.6 67.84|68.63 68.72 68.88 69.04|71.02|71.82 71.92""".split('|')]
words=[]
for (s,e,_g),tx,st in zip(P,TX,ST):
    ws=tx.split(); assert len(ws)==len(st),tx
    st=[s]+st[1:]+[e]; words+=[(w,st[k],st[k+1]-.02) for k,w in enumerate(ws)]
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
