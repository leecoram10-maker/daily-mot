"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.0; END_LAST=61.95; TOTAL=63.0; SR=44100
P=[(.10,1.72,.35),(2.38,2.85,.3),(3.37,4.08,.4),(4.68,6.32,.45),(6.88,7.43,.45),(8.07,9.04,.35),(9.45,10.75,.45),(11.28,12.17,.35),(12.49,13.24,.3),(13.49,14.28,.35),(14.60,15.43,.5),(15.96,16.73,.3),(17.14,18.38,.4),(18.70,19.31,.25),(19.55,20.22,.5),(20.77,21.66,.45),(22.04,23.26,.5),
(23.76,25.08,.35),(25.40,26.45,.5),(26.80,27.65,.3),(27.93,29.15,.5),(29.58,31.19,.35),(31.54,32.32,.4),(32.69,33.35,1.0),(35.07,35.78,.4),(36.34,36.94,.45),(37.59,38.13,.4),(38.67,39.17,.55),(39.68,40.63,.45),(41.08,41.91,.5),
(42.37,43.45,.35),(43.84,45.46,.5),(45.98,47.15,.4),(47.68,48.37,.4),(48.88,49.59,.55),(50.09,51.29,.6),(51.80,52.52,.5),(52.96,54.03,.4),(54.44,55.13,.5),(55.55,56.12,.5),(56.65,57.49,1.1),(59.03,59.77,.35),(60.16,61.54,.55),(62.05,62.68,1.1),(63.29,64.01,.6),(64.47,65.53,0)]
W="You .10 .24|nodded .32 .64|at .68 .72|a .8 .84|bloke .88 1.12|in 1.2 1.24|the 1.28 1.36|gym. 1.44 1.75|Once. 2.4 2.88|Two 3.38 3.52|years 3.6 3.76|ago. 3.84 4.12|Now 4.70 4.88|you 4.96 5.04|have 5.12 5.2|to 5.24 5.28|do 5.36 5.4|it 5.44 5.6|every 5.68 5.92|day. 6.0 6.35|Forever. 6.9 7.45|You 8.08 8.16|don't 8.2 8.32|know 8.4 8.48|his 8.56 8.64|name. 8.72 9.06|You'd 9.46 9.68|take 9.76 9.84|a 9.92 10.08|bullet 10.16 10.4|for 10.44 10.5|him. 10.54 10.78|There 11.3 11.44|are 11.52 11.6|rules. 11.68 12.2|One 12.5 12.64|nod 12.72 12.88|in. 12.96 13.26|One 13.5 13.68|nod 13.76 13.92|out. 14 14.3|Never 14.62 14.96|speak. 15.08 15.45|Then 15.97 16.16|one 16.24 16.4|day, 16.48 16.75|you 17.15 17.28|pass 17.4 17.52|him 17.64 17.76|twice. 17.88 18.4|You 18.72 18.88|panic. 18.95 19.33|You 19.56 19.68|salute. 19.76 20.24|He 20.78 20.88|salutes 20.96 21.28|back. 21.36 21.68|So 22.06 22.4|that's 22.48 22.64|what 22.68 22.72|you 22.8 22.88|do 22.96 23.04|now. 23.08 23.28|Then 23.78 24|you 24.08 24.16|see 24.24 24.32|him 24.36 24.4|in 24.48 24.56|Tesco. 24.62 25.1|In 25.42 25.68|jeans. 25.76 26.47|You 26.82 26.96|both 27.08 27.2|hide. 27.28 27.67|Behind 27.95 28.16|the 28.24 28.32|same 28.4 28.64|yoghurts. 28.68 29.17|Who's 29.6 29.76|that? 29.84 30.15|says 30.35 30.56|your 30.6 30.64|girlfriend. 30.72 31.2|My 31.56 31.68|best 31.76 31.92|mate. 32 32.34|What's 32.7 32.84|he 32.88 32.96|called? 33.02 33.37|Then 35.09 35.2|Monday. 35.28 35.8|He's 36.36 36.48|not 36.56 36.64|there. 36.7 36.95|Tuesday. 37.6 38.15|Not 38.68 38.88|there. 38.94 39.19|You 39.7 39.84|nod 39.92 40|at 40.08 40.16|Kev. 40.24 40.65|It's 41.1 41.28|not 41.36 41.44|the 41.48 41.52|same. 41.58 41.93|You 42.38 42.48|put 42.56 42.64|up 42.72 42.8|posters. 42.92 43.47|You've 43.85 44|only 44.12 44.24|ever 44.4 44.56|seen 44.68 44.84|him 44.88 45.0|nodding. 45.06 45.48|You 46.0 46.16|find 46.24 46.32|him 46.4 46.48|in 46.52 46.56|hospital. 46.64 47.17|Broken 47.7 48|neck. 48.06 48.39|He 48.89 48.96|can't 49.04 49.28|nod. 49.34 49.61|So 50.1 50.4|he 50.68 50.8|blinks. 50.84 51.31|You 51.81 51.92|blink 52.0 52.16|back. 52.22 52.54|You 52.97 53.12|finally 53.2 53.6|speak. 53.66 54.05|What 54.45 54.64|happened? 54.70 55.15|I 55.56 55.68|nodded... 55.76 56.14|at 56.66 56.8|someone 56.9 57.12|else. 57.2 57.51|You 59.04 59.2|walk 59.32 59.44|out. 59.5 59.79|A 60.17 60.24|stranger 60.32 60.8|holds 60.9 61.06|the 61.1 61.16|door. 61.2 61.56|He 62.06 62.16|nods. 62.24 62.7|Don't 63.3 63.6|do 63.68 63.76|it. 63.8 64.03|Don't 64.48 64.84|do 64.99 65.2|it. 65.26 65.55"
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
