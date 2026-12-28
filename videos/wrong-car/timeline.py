"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.03; END_LAST=58.5; TOTAL=63.0; SR=44100
Q=[(0.25, "You're in a car", [0.153, 0.202, 0.322, 0.482]), (0.45, "with a woman you've never met.", [1.122, 1.242, 1.362, 1.642, 2.002, 2.362]), (0.3, 'You were waiting for your mate Danny.', [2.962, 3.082, 3.202, 3.522, 3.642, 3.802, 4.002]), (0.4, "He's late.", [4.642, 4.882]), (0.35, 'She pulled up and said, you getting in?', [5.602, 5.815, 6.002, 6.162, 6.442, 6.946, 7.042, 7.282]), (0.5, 'And you said, yeah.', [7.899, 8.002, 8.202, 8.642]), (0.35, "She's a taxi driver.", [9.429, 9.602, 9.762, 10.482]), (0.5, "You didn't order a taxi.", [10.882, 11.122, 11.482, 11.682, 11.762]), (0.3, "Now she's crying.", [12.722, 12.922, 13.282]), (0.35, "It's her boyfriend.", [14.055, 14.242, 14.442]), (0.35, 'He missed their anniversary.', [15.229, 15.362, 15.522, 15.682]), (0.5, 'He was helping some idiot move a sofa.', [16.695, 16.802, 16.962, 17.322, 17.522, 17.922, 18.082, 18.362]), (0.3, 'You got a new sofa last week.', [19.122, 19.282, 19.402, 19.562, 19.802, 20.082, 20.402]), (0.35, 'Danny helped you carry it.', [20.962, 21.282, 21.482, 21.602, 21.922]), (0.5, "Now that's a good mate.", [22.402, 22.722, 23.042, 23.282, 23.522]), (0.3, "She says he's always out with this one bloke.", [24.455, 24.562, 24.722, 24.882, 25.202, 25.362, 25.562, 25.762, 26.122]), (0.45, 'Some weirdo in a red cap.', [26.996, 27.122, 27.482, 27.682, 27.842, 28.002]), (0.45, 'And you say, he sounds awful.', [28.722, 28.882, 29.162, 29.742, 29.922, 30.162]), (0.4, 'She says, should I dump him?', [31.015, 31.122, 31.802, 31.922, 32.202, 32.402]), (0.5, 'And you go, yeah.', [32.962, 33.122, 33.282, 34.002]), (0.35, 'So she rings him. On speaker.', [34.869, 34.962, 35.162, 35.442, 36.002, 36.162]), (0.35, "He's in bits. He's begging.", [36.855, 37.162, 37.362, 38.055, 38.442]), (0.35, 'Poor lad.', [39.202, 39.522]), (0.55, 'He even sounds a bit like Danny.', [40.162, 40.362, 40.562, 40.882, 40.962, 41.122, 41.642]), (0.3, 'She hangs up.', [42.215, 42.362, 42.562]), (0.35, "She says, you've changed my life.", [43.149, 43.362, 43.989, 44.242, 44.642, 45.002]), (0.35, "Doesn't even charge you.", [45.602, 46.002, 46.242, 46.642]), (0.5, 'You feel great about yourself.', [47.25, 47.362, 47.682, 48.082, 48.322]), (0.35, 'Then your phone rings.', [49.202, 49.602, 49.762, 50.042]), (0.4, "It's Danny.", [50.722, 51.202]), (0.35, 'He can hardly speak.', [51.575, 51.682, 51.922, 52.482]), (0.4, "She's dumped me, mate.", [53.328, 53.602, 53.922, 54.082]), (0.6, 'Some bloke in her taxi told her to.', [54.749, 54.882, 55.202, 55.362, 55.602, 55.962, 56.322, 56.482]), (0.5, 'You look at the taxi.', [57.122, 57.282, 57.402, 57.522, 57.802]), (0.55, 'You look at your cap.', [58.562, 58.722, 58.882, 59.042, 59.202]), (0.3, "He says, I'm gonna find him.", [60.055, 60.242, 60.786, 60.922, 61.202, 61.682]), (0.45, 'Will you help me look?', [61.975, 62.042, 62.162, 62.322, 62.522]), (0.4, 'And you go, yeah.', [63.042, 63.202, 63.362, 64.522])]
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
