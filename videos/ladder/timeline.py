"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.1; END_LAST=58.5; TOTAL=63.0; SR=44100
Q=[(0.3, "You're holding a ladder", [0.153, 0.322, 0.522, 0.642]), (0.4, "for a man you've never met.", [1.362, 1.482, 1.602, 1.842, 2.162, 2.562]), (0.35, 'He said, you got a sec, mate?', [3.122, 3.282, 3.906, 4.002, 4.122, 4.242, 4.402]), (0.45, 'And you said, yeah.', [5.042, 5.202, 5.402, 5.842]), (0.45, 'That was forty minutes ago.', [6.629, 6.722, 7.122, 7.442, 7.762]), (0.3, "He's gone in through the window.", [8.629, 8.802, 8.962, 9.122, 9.282, 9.762]), (0.3, "He's working in the dark.", [10.242, 10.562, 10.762, 10.882, 11.282]), (0.4, 'In gloves.', [11.682, 11.922]), (0.45, 'Must be a decorator.', [12.935, 13.002, 13.122, 13.362]), (0.3, 'He passes you down a telly.', [14.402, 14.562, 14.962, 15.122, 15.282, 15.442]), (0.3, 'Nice telly.', [16.162, 16.482]), (0.4, "You've got the same one.", [17.202, 17.362, 17.482, 17.602, 17.922]), (0.3, 'Then a PlayStation.', [18.829, 18.922, 19.042]), (0.3, "You've got one of them and all.", [20.162, 20.402, 20.522, 20.642, 20.802, 20.922, 21.042]), (0.4, "This bloke's got great taste.", [21.682, 22.002, 22.362, 22.562, 22.962]), (0.25, "Then he shouts, d'you want these trainers?", [23.895, 24.002, 24.162, 24.882, 25.042, 25.242, 25.482]), (0.3, "They're a nine.", [26.135, 26.282, 26.402]), (0.4, "You're a nine! What are the chances?", [27.282, 27.602, 27.762, 28.362, 28.482, 28.562, 28.722]), (0.3, 'A neighbour walks past.', [29.831, 29.922, 30.242, 30.562]), (0.35, 'She says, evening. Having a clear-out?', [31.282, 31.482, 32.109, 32.722, 32.882, 32.962]), (0.45, 'And you go, yeah.', [33.911, 34.002, 34.162, 35.215]), (0.3, 'Then he passes you a dog.', [35.949, 36.082, 36.402, 36.642, 36.722, 37.042]), (0.3, "The dog goes mental. It's licking your face.", [37.642, 37.922, 38.162, 38.642, 39.322, 39.522, 39.842, 40.202]), (0.4, 'Dogs just love you.', [40.871, 41.202, 41.602, 41.922]), (0.3, "You say, what's his name?", [42.482, 42.762, 43.282, 43.442, 43.762]), (0.35, 'He checks the collar.', [44.322, 44.522, 44.722, 44.882]), (0.45, 'Biscuit.', [45.592]), (0.55, "You've got a dog called Biscuit.", [46.482, 46.882, 47.042, 47.282, 47.962, 48.242]), (0.3, 'So you help him load the van.', [49.282, 49.602, 49.802, 50.002, 50.202, 50.362, 50.482]), (0.35, 'You even do the heavy end.', [51.122, 51.322, 51.522, 51.642, 51.762, 52.082]), (0.3, 'He shakes your hand.', [52.642, 52.842, 53.122, 53.282]), (0.3, "He says, you're a lifesaver.", [53.949, 54.122, 54.779, 54.962, 55.162]), (0.45, 'You feel great about yourself.', [56.242, 56.482, 56.882, 57.202, 57.522]), (0.5, 'Then you walk round the front, to go home.', [58.322, 58.642, 58.802, 59.042, 59.202, 59.362, 59.815, 59.922, 60.162]), (0.6, "And you're already there.", [60.882, 61.082, 61.442, 62.002]), (0.4, "You've just burgled your own house.", [62.869, 63.202, 63.482, 63.842, 64.082, 64.402]), (0.5, 'You carried the telly.', [65.282, 65.522, 65.922, 66.082]), (0.3, 'Then the van pulls back up.', [66.962, 67.282, 67.522, 67.762, 68.122, 68.322]), (0.35, 'He winds the window down.', [68.802, 68.962, 69.242, 69.442, 69.922]), (0.4, 'Same time next week?', [70.429, 70.562, 70.842, 71.082]), (0.4, 'And you go, yeah.', [71.739, 71.842, 72.042, 72.962])]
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
