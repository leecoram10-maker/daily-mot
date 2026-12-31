"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.06; END_LAST=58.0; TOTAL=63.0; SR=44100
Q=[(0.12, "There's a queue for the fucking squat rack.", [0.077, 0.242, 0.402, 0.642, 0.842, 1.042, 1.442, 1.842]), (0.12, "It's outside.", [2.322, 2.802]), (0.12, "It's in the car park.", [3.402, 3.562, 3.682, 3.882, 4.082]), (0.25, "It's January the first.", [4.939, 5.242, 5.562, 5.922]), (0.12, "You've trained here six years.", [6.442, 6.642, 7.002, 7.202, 7.522]), (0.12, 'Today, you need a fucking ticket.', [8.322, 9.082, 9.202, 9.402, 9.602, 10.002]), (0.12, "You're number four hundred and twelve.", [10.871, 11.042, 11.362, 11.522, 11.842, 12.082]), (0.25, 'You get inside.', [13.099, 13.202, 13.722]), (0.12, "There's nine people on one bench.", [14.269, 14.642, 14.962, 15.242, 15.442, 15.682]), (0.12, "There's a man on the leg press.", [16.375, 16.562, 16.642, 16.842, 16.962, 17.162, 17.442]), (0.12, "He's facing the wrong fucking way.", [17.991, 18.282, 18.722, 18.882, 19.202, 19.602]), (0.12, "Someone's put a treadmill on fifteen.", [20.402, 20.722, 20.842, 20.962, 21.442, 21.602]), (0.12, "Nobody's seen him since.", [22.829, 23.042, 23.202, 23.442]), (0.25, 'You find one dumbbell.', [24.242, 24.402, 24.802, 25.042]), (0.12, 'A bloke says, "We\'re sharing that."', [25.842, 26.002, 26.242, 26.762, 27.122, 27.362]), (0.12, "There's six of them.", [28.002, 28.322, 28.642, 28.802]), (0.25, "You ask how long they've got left.", [29.362, 29.522, 29.762, 29.922, 30.042, 30.242, 30.562]), (0.12, 'He says, "It\'s a lifestyle now, mate."', [31.122, 31.362, 31.909, 32.042, 32.122, 32.642, 32.922]), (0.12, "He's in fucking jeans.", [33.522, 33.802, 34.002, 34.482]), (0.35, 'Week two.', [35.602, 35.842]), (0.12, 'Half of them are gone.', [36.562, 36.802, 36.922, 37.002, 37.122]), (0.12, 'Week three.', [37.842, 38.082]), (0.12, "It's just the jeans bloke.", [38.802, 39.122, 39.322, 39.442, 39.762]), (0.35, 'February the first.', [40.482, 40.882, 41.242]), (0.12, "It's empty.", [41.762, 42.082]), (0.12, 'Every rack.', [42.802, 43.362]), (0.12, 'Every bench.', [43.682, 44.082]), (0.12, 'All fucking yours.', [44.642, 45.042, 45.522]), (0.3, 'You load the bar.', [46.322, 46.482, 46.642, 47.002]), (0.12, 'You get under it.', [47.362, 47.522, 47.682, 48.202]), (0.3, 'And the lights go off.', [48.562, 48.682, 48.842, 49.042, 49.202]), (0.45, 'The owner walks in.', [49.922, 50.122, 50.322, 50.642]), (0.12, 'He says, "We\'re shutting, mate.', [51.149, 51.322, 51.909, 52.042, 52.402]), (0.12, 'Nobody\'s fucking paying."', [52.882, 53.282, 53.682]), (0.25, 'You say, "I\'m paying."', [54.402, 54.802, 55.149, 55.482]), (0.35, 'He looks at his list.', [56.299, 56.402, 56.522, 56.642, 56.802]), (0.35, 'He says, "You cancelled in twenty twenty-one."', [57.442, 57.682, 58.299, 58.402, 58.882, 59.042, 59.362])]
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
