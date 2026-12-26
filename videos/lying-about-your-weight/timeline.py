"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.0; END_LAST=61.6; TOTAL=63.0; SR=44100
P=[(.13,1.06,.35),(1.40,2.29,.45),(2.79,3.46,.8),(3.89,5.01,.55),(5.39,7.16,.45),(7.74,9.29,.75),(9.81,10.70,.4),(11.13,11.84,.6),(12.26,12.69,.2),(12.93,13.92,.6),(14.25,17.32,.75),
(17.79,18.30,.35),(18.72,19.90,.95),(20.20,21.07,.65),(21.65,22.07,.7),(22.57,23.13,.35),(23.48,24.85,.7),(25.40,26.20,.8),(26.66,27.71,1.0),(28.10,29.39,.6),(29.81,30.50,.5),(30.94,31.74,.65),(32.15,33.07,.95),(33.69,34.57,.95),
(35.05,35.66,.45),(36.04,38.26,.6),(38.63,39.32,.7),(39.73,40.54,.55),(40.90,41.55,1.15),(42.28,43.31,1.1),(43.91,45.04,.45),(45.47,45.95,.35),(46.32,47.33,.45),(47.63,48.95,.95),(49.47,50.76,1.6),(52.21,53.07,0)]
W="What .08 .24|do .32 .4|you .48 .56|weigh? .64 1.05|says 1.44 1.6|the 1.68 1.76|trainer. 1.96 2.3|You 2.8 2.96|panic. 3.1 3.5|Thirteen 4 4.4|stone. 4.56 5.02|You 5.44 5.52|are 5.6 5.84|not 6.04 6.24|thirteen 6.28 6.64|stone. 6.8 7.17|You 7.76 7.84|were 7.92 8|thirteen 8.04 8.32|stone 8.48 8.64|at 8.72 8.88|school. 9.0 9.3|He 9.84 9.92|writes 10.04 10.16|it 10.24 10.32|down. 10.4 10.72|In 11.2 11.36|pen. 11.44 11.86|Great. 12.3 12.7|I'll 12.95 13.04|weigh 13.12 13.2|you 13.28 13.36|Thursday. 13.44 13.94|So 14.32 14.48|now 14.56 14.64|you've 14.72 14.8|got 14.88 15.12|three 15.28 15.44|days 15.52 15.84|to 15.88 15.92|become 16 16.24|your 16.32 16.48|own 16.56 16.8|lie. 16.88 17.34|Monday. 17.84 18.32|You 18.8 18.88|cut 18.96 19.04|your 19.12 19.2|toenails. 19.28 19.92|You 20.24 20.32|weigh 20.4 20.48|yourself. 20.56 21.09|Nothing. 21.68 22.09|Tuesday. 22.6 23.15|You 23.52 23.68|shave 23.76 24.16|everything. 24.25 24.87|Everything. 25.44 26.22|Even 26.72 26.88|the 26.96 27|eyebrows. 27.04 27.73|You've 28.16 28.4|gained 28.48 28.8|a 28.84 28.88|pound. 28.96 29.41|You 29.84 29.92|look 30 30.08|down. 30.16 30.52|It's 30.96 31.12|the 31.2 31.28|cat. 31.36 31.76|You 32.24 32.32|move 32.44 32.56|the 32.64 32.72|cat. 32.8 33.09|It 33.7 33.76|wasn't 33.84 34.08|the 34.12 34.16|cat. 34.24 34.59|Thursday. 35.1 35.68|You 36.08 36.16|turn 36.24 36.4|up 36.48 36.66|bald, 36.76 37.2|in 37.38 37.44|a 37.52 37.56|paper 37.6 37.84|towel. 37.92 38.28|You 38.72 38.8|step 38.88 39.08|on. 39.12 39.34|You 39.76 39.84|breathe 39.92 40.16|out. 40.24 40.56|All 40.96 41.12|of 41.16 41.2|it. 41.28 41.57|Fourteen 42.35 42.8|stone. 42.88 43.33|The 43.95 44.05|trainer 44.15 44.4|sighs. 44.48 45.06|Mate. 45.5 45.97|Everyone 46.4 46.8|lies. 46.88 47.35|I 47.7 47.8|added 47.84 48|a 48.04 48.08|stone 48.16 48.4|on 48.44 48.52|Monday. 48.56 48.97|Now, 49.5 49.74|how 49.97 50.13|tall 50.2 50.36|are 50.42 50.5|you? 50.54 50.78|Six 52.25 52.6|foot. 52.68 53.09"
words=[(lambda p:(p[0],float(p[1]),float(p[2])))(w.rsplit(' ',2)) for w in W.split('|')]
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
    i=max([j for j in range(len(P)) if P[j][0]<=s+.12] or [0]); f=lambda q:ph[i]['s']+(q-P[i][0])/R
    st=ph[i]['s'] if i not in seen else f(s); seen.add(i)
    wo.append(dict(w=w,s=round(max(st,ph[i]['s']-.03),3),e=round(min(max(f(e),st+.06),ph[i]['e']+.12),3),p=i))
assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
