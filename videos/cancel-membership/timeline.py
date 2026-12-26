"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=62.1; TOTAL=63.0; SR=44100
P=[(.15,2.40,.45),(3.05,3.95,.3),(4.29,6.37,.45),(6.79,8.58,.5),(9.08,9.94,.35),(10.34,11.55,.35),(11.97,13.65,.5),(14.22,15.85,.5),(16.32,16.95,.35),(17.29,19.10,.45),(19.50,20.55,.4),(20.94,22.39,.45),(22.81,23.78,.25),(24.07,24.99,.45),(25.36,26.70,.5),
(27.17,28.56,.65),(29.20,30.78,.6),(31.26,32.37,.55),(32.82,33.90,.4),(34.33,35.82,.45),(36.16,39.43,.4),(39.77,41.24,.4),(41.65,42.68,.5),(43.14,44.35,.45),(44.79,45.86,.55),(46.37,48.30,.45),(48.75,49.71,.4),(50.12,50.60,.5),
(51.11,52.08,.6),(52.58,53.22,.5),(53.73,54.48,.75),(54.95,56.06,.4),(56.38,57.17,.4),(57.51,58.19,.4),(58.47,59.33,.35),(59.59,60.41,.3),(60.65,61.48,.6),(61.85,63.33,.35),(63.58,65.84,1.2),(67.69,69.42,0)]
W="You .16 .24|haven't .32 .56|been .64 .72|to .76 .8|the .88 .96|gym 1.04 1.28|in 1.5 1.55|eight 1.6 1.76|months. 1.84 2.36|You're 3.09 3.2|still 3.28 3.44|paying. 3.52 3.95|Thirty 4.4 4.64|quid 4.72 4.84|a 4.88 4.96|month, 5.04 5.52|to 5.6 5.68|feel 5.8 5.92|guilty. 5.96 6.4|So 6.88 6.96|today, 7.04 7.5|you're 7.72 7.92|cancelling. 8 8.6|You 9.12 9.2|try 9.32 9.44|the 9.52 9.6|app. 9.68 9.95|There's 10.36 10.48|a 10.52 10.56|button 10.72 10.88|for 10.92 10.96|join. 11.12 11.6|There's 11.96 12.08|a 12.12 12.16|button 12.24 12.48|for 12.56 12.72|join 12.96 13.2|again. 13.4 13.7|There's 14.293 14.56|no 14.68 14.8|button 14.96 15.12|for 15.2 15.28|cancel. 15.36 15.9|You 16.4 16.48|ring 16.56 16.64|up. 16.72 17|You're 17.32 17.44|number 17.6 17.76|400 17.84 18.48|in 18.56 18.64|the 18.68 18.72|queue. 18.8 19.1|So 19.6 19.68|you 19.76 19.92|go 20.04 20.16|in. 20.24 20.6|The 20.96 21.04|door 21.16 21.28|doesn't 21.36 21.6|recognise 21.68 22.16|you. 22.24 22.4|Kev's 22.84 23.12|on 23.16 23.2|the 23.28 23.36|desk. 23.42 23.8|You 24.1 24.24|came 24.36 24.48|back! 24.56 25|He's 25.36 25.6|already 25.68 26.16|crying. 26.24 26.7|You 27.2 27.36|say 27.44 27.52|you'd 27.6 27.68|like 27.76 27.92|to 27.96 28|cancel. 28.08 28.6|The 29.2 29.28|whole 29.36 29.6|gym 29.68 29.92|goes 30 30.24|silent. 30.32 30.8|A 31.28 31.44|dumbbell 31.48 31.84|drops. 31.92 32.4|He 32.94 32.96|gets 33.08 33.2|out 33.28 33.36|a 33.44 33.48|form. 33.52 33.95|The 34.32 34.48|form 34.56 35.04|has 35.12 35.2|a 35.36 35.42|form. 35.45 35.85|He 36.2 36.28|needs 36.32 36.64|two 36.76 36.88|bills, 36.92 37.36|a 37.44 37.52|witness, 37.6 38.08|and 38.16 38.24|a 38.32 38.4|letter 38.52 38.64|from 38.72 38.88|your 38.96 39.04|mum. 39.12 39.45|Then 39.84 40.16|he 40.24 40.32|dims 40.4 40.64|the 40.68 40.72|lights. 40.8 41.27|He's 41.653 41.76|made 41.84 41.92|a 41.98 42.03|slideshow. 42.08 42.7|That's 43.2 43.44|you 43.52 43.6|on 43.68 43.76|day 43.84 44|one. 44.08 44.4|Look 44.8 44.88|how 44.96 45.12|happy 45.2 45.44|you 45.52 45.6|were. 45.68 45.9|Was 46.389 46.48|it 46.56 46.64|something 46.72 46.96|I 47.05 47.12|did? 47.2 47.5|he 47.85 47.92|says. 48 48.3|It's 48.789 48.96|not 49.04 49.12|you, 49.2 49.36|Kev. 49.4 49.75|It's 50.16 50.32|me. 50.4 50.65|Is 51.107 51.2|there 51.28 51.36|another 51.44 51.76|gym? 51.84 52.1|No, 52.6 52.84|Kev. 52.88 53.25|It's 53.76 53.92|the 54 54.08|sofa. 54.2 54.5|He 54.96 55.12|slides 55.28 55.44|you 55.48 55.52|the 55.6 55.68|pen. 55.76 56.1|Finally. 56.5 57.2|You 57.6 57.68|sign 57.76 57.92|it. 58 58.2|You 58.55 58.64|shake 58.76 58.88|hands. 58.96 59.35|You 59.65 59.76|walk 59.84 60.08|out. 60.16 60.45|You're 60.72 60.96|free. 61.05 61.5|Then 61.92 62.32|your 62.44 62.56|phone 62.68 62.8|buzzes. 62.88 63.35|Congratulations 63.591 64.4|on 64.48 64.56|your 64.68 64.8|ten 64.92 65.04|year 65.12 65.2|membership! 65.28 65.85|You'll 67.747 68|definitely 68.08 68.56|go 68.64 68.8|on 68.88 68.96|Monday. 69.05 69.45"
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
