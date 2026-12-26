"""Cut take B into phrases, tighten to 63s, write vo.wav + timeline.json (phrases, words, mouth envelope)."""
import json,subprocess,numpy as np,soundfile as sf
R=1.06; END_LAST=62.15; TOTAL=63.0; SR=44100
P=[(0.11,2.92,.35),(3.43,4.13,.5),(4.85,5.75,.3),(6.16,6.84,.55),(7.39,7.97,.25),(8.39,8.90,.3),(9.42,12.07,.4),(12.43,13.20,.2),(13.51,14.03,.3),(14.41,17.58,.45),
(18.05,20.40,.3),(20.83,23.73,.25),(24.07,25.15,.45),(25.59,27.19,.2),(27.55,28.47,.75),(29.18,31.05,.5),(31.56,34.52,.3),(34.97,36.61,.35),(37.00,40.32,.45),(40.78,41.43,.5),
(41.91,43.01,.2),(43.30,44.81,.2),(45.09,46.01,.45),(46.42,50.21,.35),(50.67,51.86,.4),(52.39,52.97,.3),(53.34,54.00,.35),(54.39,54.77,.55),(55.20,56.25,.3),(56.63,57.49,.35),
(57.92,58.68,.2),(58.96,59.84,.35),(60.29,62.23,.5),(62.78,65.22,.45),(65.74,67.01,1.15),(68.11,68.54,0)]
W="""A .08 .16|guy .24 .4|at .44 .48|the .56 .64|gym .72 1.04|asks 1.12 1.44|how 1.52 1.6|many 1.68 1.84|sets 1.92 2.16|you've 2.2 2.32|got 2.4 2.48|left. 2.56 3.16|You 3.44 3.52|say 3.6 3.76|two. 3.84 4.48|You've 4.869 4.96|got 5.04 5.12|five. 5.28 5.96|You 6.16 6.24|panicked. 6.32 7.08|It's 7.36 7.52|Monday. 7.6 8.08|Chest 8.4 8.64|day. 8.72 9.2|You 9.44 9.52|waited 9.64 9.92|twenty-five 10 10.8|minutes 10.96 11.28|for 11.36 11.44|this 11.52 11.6|bench. 11.68 12.2|"No 12.45 12.56|rush, 12.64 12.84|mate," 12.88 13.44|he 13.52 13.6|says. 13.68 14.2|Then 14.4 14.48|he 14.56 14.64|stands 14.84 15.04|right 15.12 15.36|there, 15.48 15.92|arms 16.08 16.24|folded, 16.32 16.96|rushing 17 17.36|you. 17.44 17.84|Now 18.06 18.24|you 18.32 18.4|can't 18.48 18.64|rest. 18.8 19.32|You 19.44 19.52|can't 19.6 19.76|scroll. 19.84 20.8|You 20.88 20.96|do 21 21.04|the 21.12 21.28|two 21.36 21.44|fastest, 21.68 22.32|ugliest 22.4 22.8|sets 22.92 23.04|of 23.08 23.12|your 23.2 23.36|life, 23.52 24|and 24.08 24.16|act 24.24 24.32|like 24.4 24.48|they 24.52 24.56|were 24.64 24.72|light. 24.8 25.52|You 25.6 25.68|wipe 25.76 25.92|the 25.96 26|bench. 26.08 26.72|You 26.76 26.8|say, 26.88 27.32|"All 27.55 27.68|yours, 27.76 28.04|boss." 28.08 28.88|You 29.2 29.28|have 29.36 29.52|never 29.68 30|said 30.16 30.32|boss 30.4 30.64|before. 30.72 31.52|Now 31.6 31.76|you've 31.84 31.92|got 32 32.16|half 32.24 32.4|a 32.48 32.56|chest 32.68 32.8|workout 32.88 33.36|and 33.44 33.68|nowhere 33.76 34.08|to 34.16 34.24|go. 34.36 34.96|You 35.04 35.12|refill 35.28 35.68|a 35.8 35.92|full 36 36.08|bottle. 36.24 36.96|You 37.04 37.12|sit 37.2 37.28|on 37.32 37.36|a 37.44 37.6|machine 37.76 37.92|you 38.04 38.16|don't 38.2 38.4|understand, 38.56 39.2|facing 39.28 39.6|the 39.68 39.76|wrong 39.88 40|way. 40.08 40.72|You 40.8 40.88|look 40.96 41.04|back. 41.12 41.64|He's 41.92 42|not 42.08 42.16|even 42.24 42.4|lifting. 42.56 43.28|He's 43.32 43.44|sat 43.52 43.68|on 43.8 43.92|your 44 44.24|bench. 44.32 45.04|On 45.12 45.2|his 45.32 45.44|phone. 45.52 46.4|So 46.48 46.64|you 46.72 46.88|go 46.96 47.04|to 47.08 47.12|the 47.2 47.28|toilets, 47.32 47.84|and 47.92 48|come 48.08 48.24|back 48.32 48.48|in 48.52 48.56|a 48.6 48.64|hat 48.8 48.96|and 49.04 49.12|a 49.2 49.28|fake 49.36 49.52|moustache. 49.6 50.4|"How 50.68 50.72|many 50.8 50.88|sets 50.96 51.2|you 51.28 51.36|got 51.44 51.52|left?" 51.68 52.32|He 52.46 52.48|looks 52.6 52.72|up. 52.8 53.28|He 53.36 53.44|panics. 53.52 54.2|"Two." 54.4 55.2|You 55.27 55.28|get 55.36 55.44|your 55.52 55.6|bench 55.68 55.92|back. 56.08 56.56|Three 56.64 56.8|sets 56.88 57.12|to 57.16 57.2|go. 57.28 57.92|You 57.96 58|lie 58.08 58.24|down. 58.32 58.96|You 59 59.04|grip 59.12 59.36|the 59.4 59.44|bar. 59.52 59.84|And 60.3 60.48|someone 60.64 61.12|taps 61.28 61.52|your 61.6 61.76|shoulder. 61.92 62.32|It's 62.8 62.92|a 62.96 63|guy 63.04 63.2|in 63.28 63.36|a 63.41 63.47|hat, 63.52 64.08|and 64.12 64.16|a 64.24 64.32|fake 64.4 64.56|moustache. 64.6 65.44|"How 65.75 65.84|many 65.92 66|sets 66.08 66.24|you 66.32 66.4|got 66.48 66.56|left, 66.64 66.8|mate?" 66.92 67.68|"Two." 68.15 68.96"""
words=[(lambda p:(p[0],float(p[1]),float(p[2])))(w.rsplit(' ',2)) for w in W.split('|')]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/voB.mp3','-ar',str(SR),'-ac','1','b44.wav'],check=True)
a,_=sf.read('b44.wav',dtype='float32')
pre,post=.05,.10
sp=sum((e-s) for s,e,_ in P)/R; g=sum(x[2] for x in P); k=(END_LAST-.06-sp)/g
print('speech %.2f gaps %.2f gap scale %.3f'%(sp,g,k))
out=np.zeros(int(TOTAL*SR),'f'); t=.06; ph=[]
for i,(s,e,gap) in enumerate(P):
    s0=max(0,s-pre); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
    x=a[int(s0*SR):int(e0*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    sf.write('seg.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','seg.wav','-af',f'atempo={R}','seg2.wav'],check=True)
    y,_=sf.read('seg2.wav',dtype='float32'); st=max(0,int((t-(s-s0)/R)*SR)); n=min(len(y),len(out)-st); out[st:st+n]+=y[:n]
    ph.append(dict(s=t,e=t+(e-s)/R,src=s)); t+=(e-s)/R+gap*k
sf.write('vo.wav',out,SR)
wo=[]
for w,s,e in words:
    i=max(j for j in range(len(P)) if P[j][0]<=s+.18); f=lambda q:ph[i]['s']+(q-P[i][0])/R
    wo.append(dict(w=w,s=round(max(f(s),ph[i]['s']-.03),3),e=round(min(f(e),ph[i]['e']+.12),3),p=i))
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
