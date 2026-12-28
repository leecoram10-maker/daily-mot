"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=58.3; TOTAL=63.0; SR=44100
Q=[(0.3, "You're about to bench a hundred kilos.", [0.08, 0.4, 0.6, 0.72, 1.12, 1.28, 1.76]), (0.4, 'You can bench seventy.', [3.04, 3.2, 3.4, 3.6]), (0.3, "But there's a girl on the next bench.", [4.64, 4.76, 4.92, 5.04, 5.32, 5.4, 5.52, 5.76]), (0.4, "So it's a hundred.", [6.72, 6.84, 7.0, 7.173]), (0.3, 'You ask a bloke for a spot.', [8.08, 8.24, 8.44, 8.56, 8.92, 9.04, 9.2]), (0.5, 'Biggest mistake of your life.', [10.16, 10.56, 11.12, 11.28, 11.52]), (0.2, 'You unrack it.', [12.528, 12.64, 13.16]), (0.7, 'It drops like a piano.', [13.76, 13.92, 14.32, 14.48, 14.587]), (0.35, 'Then it stops.', [15.664, 15.76, 15.92]), (0.4, 'And it floats back up.', [16.949, 17.04, 17.24, 17.56, 17.76]), (0.35, 'All you, mate!', [18.4, 18.64, 18.88]), (0.25, 'It is not you.', [19.68, 19.84, 20.16, 20.64]), (0.4, "He's basically doing deadlifts.", [21.24, 21.56, 22.04, 22.24]), (0.15, 'Two.', [23.44]), (0.25, 'All you!', [24.1, 24.24]), (0.15, 'Three.', [24.95]), (0.45, 'Light weight!', [25.55, 26.0]), (0.35, 'You let go.', [27.017, 27.12, 27.28]), (0.35, 'Completely.', [28.0]), (0.35, "It's still going up.", [29.12, 29.44, 29.84, 30.16]), (0.2, 'Ten reps!', [30.8, 31.12]), (0.55, 'The whole gym goes mental.', [31.84, 32.0, 32.32, 32.64, 33.12]), (0.1, 'Was that all you?', [34.04, 34.16, 34.44, 34.72]), (0.35, 'she says.', [35.337, 35.52]), (0.3, 'You look at him.', [36.24, 36.4, 36.52, 36.64]), (0.4, 'He looks at you.', [37.36, 37.56, 37.76, 37.96]), (0.45, 'He winks.', [38.7, 38.8]), (0.35, 'Yeah.', [39.7]), (0.5, 'Warm-up.', [40.32]), (0.3, "By Friday, you're on the gym's wall.", [41.187, 41.36, 42.04, 42.24, 42.36, 42.48, 42.88]), (0.35, "By Sunday, you're in a competition.", [43.64, 43.84, 44.52, 44.68, 44.76, 44.88]), (0.2, "There's a crowd.", [46.04, 46.2, 46.32]), (0.2, "There's a judge.", [47.0, 47.2, 47.36]), (0.45, "Your nan's made a banner.", [48.0, 48.16, 48.56, 48.72, 49.0]), (0.6, "And there's no spotter.", [49.737, 49.8, 50.16, 50.48]), (0.3, 'You lie down.', [51.585, 51.68, 51.84]), (0.35, 'You unrack it.', [52.64, 52.88, 53.28]), (0.6, 'Piano.', [53.92]), (0.3, "It's on your chest.", [54.88, 55.12, 55.32, 55.68]), (0.45, 'The room goes silent.', [56.457, 56.68, 56.96, 57.28]), (0.6, 'Your nan lowers the banner.', [58.32, 58.56, 58.8, 59.12, 59.36]), (0.35, 'Then, from the back of the crowd, you hear running.', [60.001, 60.588, 60.721, 60.881, 61.001, 61.121, 61.321, 61.921, 62.081, 62.401]), (0.0, 'All you, mate!', [63.041, 63.361, 63.601])]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same'); TH=np.percentile(en,95)*.045
P=[]
for i,(g,tx,w) in enumerate(Q):# true edges of each phrase from the loudness of the take
    q=en>TH; k=int((w[0]+.12)*100)
    while k<len(en)-1 and not q[k]:k+=1
    b0=int((Q[i-1][2][-1]+.15)*100) if i else 0
    while k>b0 and q[max(0,k-6):k].any():k-=1
    if i and k<=b0:# no silence between the lines: cut at the quietest point
        h=max(b0+2,int((w[0]+.1)*100)); k=b0+int(np.argmin(en[b0:h])); P[-1]=(P[-1][0],min(P[-1][1],k/100),*P[-1][2:]); print('joined',i,tx,k/100)
    s0=k; k=int((w[-1]+.12)*100)
    while k<len(en)-1 and q[k:k+9].any():k+=1
    if i+1<len(Q):k=min(k,int((Q[i+1][2][0]+.05)*100))
    e0=k
    P.append((s0/100,e0/100+.02,g,tx))
for p in P: print('%.2f %.2f %s'%(p[0],p[1],p[3]))
TX=[p[3] for p in P]; P=[p[:3] for p in P]
import re
ST=[q[2] for q in Q]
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
