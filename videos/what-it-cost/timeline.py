"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.09; END_LAST=59.9; TOTAL=61.5; SR=44100
Q=[(0.05, "Your girlfriend's just sold your e-bike for four hundred quid.", [0.082, 0.242, 0.802, 0.962, 1.242, 1.402, 1.882, 2.082, 2.242, 2.642]), (0.12, "Because that's what you told her it cost.", [3.642, 3.762, 3.962, 4.082, 4.282, 4.562, 4.682, 4.802]), (0.12, 'It was five fucking grand.', [5.591, 5.682, 6.002, 6.402, 6.802]), (0.3, "The buyer's ten minutes away.", [7.895, 8.042, 8.402, 8.562, 8.882]), (0.12, "You can't tell her.", [9.469, 9.602, 9.922, 10.362]), (0.12, "And you can't let it go.", [10.749, 10.882, 11.042, 11.322, 11.442, 11.602]), (0.12, 'You say, "It\'s got sentimental value."', [12.402, 12.682, 13.189, 13.402, 13.642, 14.242]), (0.12, 'She says, "You\'ve had it three weeks."', [15.082, 15.282, 15.909, 16.082, 16.242, 16.482, 16.802]), (0.16, 'You say, "It\'s broken."', [17.682, 17.922, 18.469, 18.882]), (0.12, 'She says, "I told him that.', [19.602, 19.842, 20.539, 20.602, 20.802, 20.962]), (0.12, 'He doesn\'t mind."', [21.415, 21.522, 21.762]), (0.18, "Of course he doesn't mind.", [22.482, 22.802, 23.042, 23.202, 23.642]), (0.3, 'Five minutes.', [24.482, 24.922]), (0.12, 'You let the tyre down.', [25.602, 25.722, 25.842, 26.002, 26.402]), (0.12, 'She pumps it back up.', [27.162, 27.282, 27.522, 27.682, 27.842]), (0.3, 'Two minutes.', [28.562, 28.722]), (0.12, 'You hide the battery.', [29.602, 29.762, 29.962, 30.242]), (0.12, 'She finds it in the washing machine.', [30.882, 31.162, 31.362, 31.482, 31.562, 31.682, 32.002]), (0.35, 'Then, a van pulls up.', [32.882, 33.362, 33.562, 33.762, 34.082]), (0.12, "It's him.", [34.642, 34.922]), (0.12, "He's brought his little lad.", [35.482, 35.642, 35.922, 36.122, 36.402]), (0.2, "It's his birthday.", [37.032, 37.242, 37.682]), (0.12, 'He holds out the four hundred.', [38.482, 38.642, 38.882, 39.122, 39.282, 39.442]), (0.16, 'And you panic.', [40.242, 40.402, 40.562]), (0.12, 'You say, "I\'ll give you five hundred to leave it."', [41.362, 41.642, 42.155, 42.322, 42.482, 42.762, 42.962, 43.282, 43.562, 43.762]), (0.25, 'He looks at you.', [44.455, 44.562, 44.722, 44.882]), (0.12, 'He looks at the bike.', [45.442, 45.602, 45.762, 45.842, 46.002]), (0.2, 'He knows.', [46.802, 46.962]), (0.25, 'He says, "Four and a half grand."', [47.842, 48.002, 48.642, 48.802, 48.922, 49.042, 49.202]), (0.3, 'Your girlfriend laughs.', [50.139, 50.282, 50.722]), (0.2, "You don't.", [51.602, 51.842]), (0.25, 'You pay him.', [52.562, 52.762, 53.122]), (0.12, 'For your own fucking bike.', [53.511, 53.602, 53.842, 54.242, 54.722]), (0.3, 'He drives off.', [55.602, 55.762, 56.082]), (0.2, "It's dead quiet.", [56.802, 57.162, 57.362]), (0.35, 'She looks at the bike.', [58.242, 58.402, 58.602, 58.722, 58.962]), (0.35, 'She looks at you.', [59.602, 59.762, 59.922, 60.082]), (0.35, 'She looks at your wrist.', [60.722, 60.882, 61.042, 61.202, 61.362]), (0.35, 'She says, "How much was that watch?"', [62.162, 62.322, 63.042, 63.282, 63.442, 63.602, 63.842])]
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
for i,(b,e) in {}.items():# quiet first or last sounds the loudness test misses
    p=P[i];P[i]=(b or p[0],e or p[1],*p[2:])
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
    lo=P[i-1][1] if i else 0; s0=max(0,s-{11:.2}.get(i,pre),(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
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
