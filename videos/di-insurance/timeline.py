"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.05; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, 'Yuh tell di insurance man somebody thief yuh bike.', [0.085, 0.245, 0.365, 0.485, 1.045, 1.365, 1.805, 2.045, 2.365]), (0.25, 'It in di kitchen.', [3.032, 3.125, 3.245, 3.365]), (0.15, 'Under a sheet.', [4.165, 4.485, 4.765]), (0.3, 'Ding dong.', [5.349, 5.605]), (0.2, 'Him come fi check.', [6.165, 6.405, 6.565, 6.725]), (0.25, 'Him say, "Weh dat?"', [7.399, 7.525, 7.845, 8.125]), (0.25, 'Yuh say, "Mi granny."', [8.679, 8.805, 9.125, 9.285]), (0.25, 'Him say, "She have handlebars."', [10.039, 10.165, 10.485, 10.725, 11.085]), (0.2, 'Yuh say, "She have arthritis."', [11.912, 12.085, 12.405, 12.565, 12.725]), (0.3, 'Him write dat down.', [13.799, 13.925, 14.285, 14.565]), (0.25, 'Him say, "When dem thief it?"', [15.152, 15.285, 15.685, 15.925, 16.165, 16.405]), (0.2, 'Yuh say, "Tuesday."', [16.919, 17.045, 17.365]), (0.25, 'Him say, "Yuh post a wheelie Wednesday."', [18.279, 18.405, 18.725, 18.965, 19.245, 19.365, 19.765]), (0.25, 'Yuh say, "Old video."', [20.552, 20.725, 21.045, 21.365]), (0.25, 'Him say, "Yuh say, Happy Wednesday."', [22.119, 22.245, 22.645, 22.885, 23.285, 23.685]), (0.25, 'Yuh start sweat.', [24.469, 24.565, 25.045]), (0.25, 'Him say, "Describe di thief."', [25.712, 25.845, 26.165, 26.725, 26.845]), (0.2, 'Yuh panic.', [27.445, 27.605]), (0.2, 'Yuh describe him.', [28.165, 28.485, 28.805]), (0.25, 'Bald head.', [29.272, 29.525]), (0.15, 'Blue tie.', [30.005, 30.245]), (0.15, 'Clipboard.', [30.725]), (0.3, 'Him look pon him clipboard.', [31.589, 31.845, 32.165, 32.325, 32.485]), (0.25, 'Den yuh granny start beep.', [33.493, 33.565, 33.685, 34.005, 34.325]), (0.2, 'Yuh say, "Her pacemaker."', [34.885, 35.045, 35.365, 35.605]), (0.2, 'Granny headlight come on.', [36.485, 36.805, 37.205, 37.445]), (0.2, 'Yuh say, "She see di light!"', [37.832, 38.005, 38.245, 38.485, 38.605, 38.725]), (0.3, 'Den yuh real granny walk in.', [39.418, 39.525, 39.765, 40.125, 40.565, 40.805]), (0.2, 'She say, "Who fuckin\' dead?!"', [41.27, 41.365, 41.685, 42.085, 42.565]), (0.3, 'Him pull off di sheet.', [43.189, 43.525, 43.685, 44.005, 44.165]), (0.25, 'Nobody talk.', [44.885, 45.365]), (0.3, 'Him look pon di bike.', [46.213, 46.325, 46.645, 46.805, 47.125]), (0.2, 'Him look pon yuh.', [47.685, 47.845, 48.085, 48.325]), (0.2, 'Him start sweat.', [48.954, 49.125, 49.525]), (0.25, 'Him say, "Weh yuh get dis?"', [50.072, 50.245, 50.565, 50.698, 50.805, 51.045]), (0.25, 'Yuh say, "Some man online. Cash."', [51.525, 51.685, 52.005, 52.365, 52.765, 53.205]), (0.3, 'Him say, "Dat a my bike."', [53.836, 54.005, 54.405, 54.645, 54.805, 55.125]), (0.25, 'Yuh say, "Somebody thief it?"', [55.754, 56.005, 56.245, 56.685, 57.085]), (0.25, 'Him say, "Mi tell dem so."', [57.479, 57.605, 58.005, 58.165, 58.405, 58.645]), (0.3, 'Yuh say, "Yuh bludclaat claim fi it too?!"', [59.118, 59.365, 59.565, 59.845, 60.485, 60.765, 60.885, 61.045]), (0.3, 'Him put back di sheet.', [61.717, 61.885, 62.085, 62.245, 62.405]), (0.3, 'Him say, "Sorry fi yuh loss."', [63.045, 63.445, 63.738, 64.085, 64.205, 64.325])]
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
for i,(b,e) in {21:(30.66,31.28),22:(None,33.16),29:(None,44.5),39:(None,61.67),40:(None,62.72)}.items():# quiet first or last sounds the loudness test misses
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
print("missing",set(range(len(P)))-seen);assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
