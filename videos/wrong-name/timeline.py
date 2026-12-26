"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=61.35; TOTAL=63.0; SR=44100
P=[(.10,3.16,.4),(3.89,5.68,.5),(6.27,8.38,.25),(8.87,9.57,.4),(9.95,11.13,.5),(11.56,13.47,.4),(13.82,14.32,.4),(14.85,15.89,.35),(16.27,19.52,.45),(19.93,21.57,.3),(21.96,23.42,.35),(23.72,25.37,.2),(25.45,26.73,.45),
(27.16,28.56,.35),(29.01,29.54,.6),(30.26,31.35,.6),(31.84,33.47,.3),(33.83,35.00,.35),(35.39,36.05,.35),(36.43,37.04,.45),(37.42,37.84,.3),(38.12,39.02,.55),(39.41,41.06,.4),(41.53,42.76,.45),(43.14,43.46,.65),
(44.09,45.02,.35),(45.40,46.21,.3),(46.54,48.68,.4),(49.08,49.90,.45),(50.36,51.04,.6),(51.56,52.01,.35),(52.42,53.40,.45),(53.87,54.24,.35),(54.54,55.79,.45),(56.20,56.85,.85),(57.51,58.34,.6),(58.79,60.43,.4),(60.86,62.07,.55),
(62.52,63.58,.35),(64.01,64.85,.4),(65.28,65.91,1.1),(67.16,68.05,.8),(69.09,69.63,0)]
W="Kev .08 .32|at .36 .4|the .48 .56|gym .64 .88|has .96 1.12|called 1.2 1.36|you 1.44 1.6|Dave 1.68 2|for 2.12 2.24|two 2.32 2.56|years. 2.64 3.16|Your 3.92 4.08|name 4.28 4.48|is 4.6 4.72|not 4.8 5.12|Dave. 5.28 6.24|The 6.32 6.4|first 6.52 6.64|time, 6.72 7.2|you 7.28 7.36|had 7.44 7.52|your 7.6 7.68|headphones 7.8 8.16|in. 8.24 8.8|You 8.88 8.96|just 9.04 9.12|nodded. 9.2 10|That 10.12 10.24|was 10.32 10.4|your 10.48 10.64|chance. 10.68 11.52|Now 11.6 11.84|he 11.92 12.16|shouts 12.2 12.48|it 12.56 12.6|across 12.64 12.96|the 13.04 13.12|gym. 13.16 13.76|DAVE! 13.83 14.8|And 14.937 14.96|you 15.04 15.2|turn 15.32 15.44|round. 15.52 16.24|You 16.32 16.4|turn 16.52 16.64|round 16.76 16.88|faster 16.96 17.28|for 17.36 17.52|Dave 17.6 18|than 18.08 18.16|you 18.24 18.32|do 18.4 18.48|for 18.52 18.56|your 18.64 18.8|own 18.88 19.12|name. 19.32 19.92|Then 20 20.24|he 20.32 20.48|tells 20.52 20.96|everyone. 21.04 21.92|The 21.96 22|receptionist 22.08 22.72|calls 22.84 22.96|you 23.04 23.12|Dave. 23.32 23.68|The 23.76 23.84|cleaner 24 24.32|calls 24.4 24.64|you 24.72 24.8|Dave. 24.96 25.24|Your 25.48 25.6|locker 25.72 26|says 26.08 26.32|Dave. 26.4 27.12|He 27.257 27.28|gets 27.36 27.44|you 27.52 27.6|a 27.64 27.68|birthday 27.76 28.16|card. 28.24 28.96|To 29.04 29.12|Dave. 29.2 30.24|You 30.373 30.4|put 30.44 30.48|it 30.56 30.6|on 30.64 30.72|your 30.8 30.88|fridge. 30.96 31.84|So 31.92 32.16|you 32.4 32.48|do 32.56 32.64|the 32.68 32.72|mature 32.76 33.12|thing. 33.2 33.52|You 33.84 33.92|join 34 34.24|a 34.32 34.4|new 34.48 34.64|gym. 34.72 35.04|New 35.44 35.52|start. 35.6 36.4|You 36.48 36.56|walk 36.68 36.8|in. 36.88 37.2|DAVE! 37.432 38.08|You 38.16 38.24|moved 38.32 38.48|here 38.56 38.64|too? 38.72 39.04|Now 39.573 39.6|your 39.68 39.84|mum 40 40.24|calls 40.32 40.56|you 40.64 40.72|Dave. 40.8 41.52|You 41.56 41.6|renew 41.68 41.92|your 42 42.08|passport. 42.16 42.92|Dave. 43.14 43.84|It's 44.08 44.24|your 44.32 44.4|wedding 44.48 44.72|day. 44.8 45.36|The 45.4 45.44|vicar 45.52 45.76|says, 45.84 46.36|Do 46.56 46.8|you, 46.88 47.2|Dave, 47.44 47.84|take 47.96 48.08|this 48.16 48.32|woman? 48.48 49.04|She 49.12 49.2|looks 49.28 49.44|at 49.52 49.6|you. 49.68 50.12|Who's 50.434 50.64|Dave? 50.72 51.52|Enough. 51.6 52.4|You 52.48 52.56|look 52.64 52.72|him 52.8 52.88|in 52.92 52.96|the 53.04 53.12|eye. 53.2 53.84|Mate. 53.92 54.5|My 54.64 54.72|name 54.88 55.04|isn't 55.12 55.44|Dave. 55.52 56.16|It's 56.24 56.4|Steve. 56.48 57.44|He 57.577 57.6|goes 57.64 57.84|quiet. 57.92 58.8|Two 58.867 59.04|years, 59.2 59.92|he 60 60.08|says. 60.24 60.8|Why 60.88 60.96|didn't 61.04 61.2|you 61.24 61.28|just 61.36 61.6|tell 61.72 61.84|me? 61.92 62.48|You 62.56 62.72|feel 62.88 63.04|terrible. 63.16 64|You 64.08 64.16|shake 64.24 64.32|his 64.4 64.48|hand. 64.56 65.28|Sorry, 65.349 65.64|Kev. 65.68 66.64|My 67.227 67.28|name's 67.36 67.52|not 67.64 67.76|Kev. 67.84 69.0|It's 69.173 69.28|Dave. 69.36 70.08"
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
