"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.09; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.12, "A bloke's taken your e-bike for a test ride.", [0.077, 0.162, 0.522, 0.722, 0.842, 1.202, 1.282, 1.362, 1.682]), (0.12, "And he's left his kid with you, so you know he's coming back.", [2.162, 2.282, 2.482, 2.642, 2.802, 3.042, 3.202, 3.442, 3.602, 3.842, 4.122, 4.442, 4.642]), (0.4, 'That was an hour ago.', [5.442, 5.602, 5.762, 5.922, 6.242]), (0.12, "At first, it's fine.", [7.122, 7.282, 7.762, 8.122]), (0.12, 'He said five minutes.', [8.562, 8.762, 8.962, 9.202]), (0.3, 'Nobody leaves their kid.', [10.002, 10.482, 10.882, 11.122]), (0.12, 'Ten minutes.', [11.975, 12.082]), (0.12, 'You say, "He\'s probably just testing the brakes."', [12.882, 13.122, 13.815, 14.202, 14.482, 14.802, 15.002, 15.122]), (0.45, 'The kid says nothing.', [15.989, 16.082, 16.482, 16.802]), (0.12, 'Twenty minutes.', [17.682, 18.002]), (0.12, 'You ring him.', [18.882, 19.042, 19.282]), (0.35, 'It goes straight to voicemail.', [19.815, 19.882, 20.162, 20.442, 20.562]), (0.12, 'Half an hour.', [21.522, 21.762, 21.922]), (0.12, "The kid's hungry.", [22.562, 22.722, 23.082]), (0.12, "So now you're making fish fingers.", [23.899, 24.002, 24.242, 24.402, 24.842, 25.042]), (0.3, 'For a hostage.', [25.762, 25.922, 26.162]), (0.35, "He doesn't like the fish fingers.", [27.109, 27.202, 27.522, 27.682, 27.882, 28.042]), (0.12, 'Forty minutes.', [29.042, 29.362]), (0.12, "He's got your remote.", [30.233, 30.402, 30.562, 30.962]), (0.12, "He's got your blanket.", [31.335, 31.522, 31.682, 31.842]), (0.35, "He's got your fucking seat.", [32.482, 32.642, 32.842, 33.002, 33.522]), (0.12, 'An hour.', [34.37, 34.562]), (0.12, "It's getting dark.", [35.282, 35.562, 35.762]), (0.12, 'You sit down next to him.', [36.482, 36.722, 36.882, 37.122, 37.322, 37.442]), (0.12, 'You say, "Listen, mate.', [38.029, 38.202, 39.058, 39.549]), (0.3, 'I\'m sure he loves you."', [39.842, 40.202, 40.402, 40.522, 40.802]), (0.35, "The kid looks at you like you're thick.", [41.349, 41.442, 41.802, 41.962, 42.082, 42.242, 42.402, 42.722]), (0.12, 'You say, "When\'s your dad coming back?"', [43.442, 43.722, 44.302, 44.482, 44.642, 44.802, 45.122]), (0.25, 'He says, "Six o\'clock."', [45.762, 45.922, 46.642, 46.882]), (0.4, 'Oh, thank fuck.', [47.682, 48.082, 48.562]), (0.2, "Then, there's a knock at the door.", [49.442, 49.962, 50.122, 50.242, 50.482, 50.602, 50.722]), (0.2, "It's a man.", [51.402, 51.562, 51.682]), (0.4, 'No bike.', [52.402, 52.642]), (0.35, 'The kid says, "Hiya, Dad."', [53.362, 53.522, 53.682, 54.242, 54.482]), (0.3, "You've never seen this man in your life.", [55.122, 55.442, 55.762, 56.042, 56.282, 56.482, 56.682, 56.882]), (0.3, 'You say, "Then who\'s got my bike?"', [57.602, 57.842, 58.402, 58.602, 58.842, 58.962, 59.322]), (0.22, 'The kid says, "Dunno.', [59.922, 60.122, 60.402, 60.954]), (0.12, 'He gave me a tenner."', [61.562, 61.682, 61.842, 61.922, 62.082])]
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
for i,(b,e) in {19:(None,32.41)}.items():# quiet first or last sounds the loudness test misses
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
    lo=P[i-1][1] if i else 0; s0=max(0,s-{}.get(i,pre),(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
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
