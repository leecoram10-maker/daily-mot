"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.03; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, "Yuh jus' pay a man eighty pound fi fix one puncture.", [0.084, 0.167, 0.407, 0.527, 0.647, 1.047, 1.447, 1.687, 1.887, 2.167, 2.527]), (0.15, 'Eighty!', [3.367]), (0.2, 'Him tek four minutes.', [4.234, 4.407, 4.727, 5.207]), (0.1, 'Him never even put down him sandwich.', [5.687, 5.847, 6.127, 6.327, 6.487, 6.647, 6.927]), (0.2, 'Yuh say, "Next time, mi do it miself."', [7.794, 7.967, 8.407, 8.727, 9.287, 9.447, 9.607, 9.847]), (0.25, 'Next morning.', [10.807, 11.287]), (0.3, 'Pssss.', [12.167]), (0.3, 'Yuh watch one video.', [13.024, 13.127, 13.607, 13.847]), (0.1, 'Di man inna di video have tools.', [14.487, 14.647, 14.847, 15.047, 15.247, 15.447, 15.967]), (0.2, 'Yuh have a spoon.', [16.624, 16.727, 16.887, 17.047]), (0.2, 'Yuh tek off di wheel.', [17.961, 18.087, 18.247, 18.487, 18.567]), (0.1, 'Five bolts come out.', [19.207, 19.527, 19.847, 20.007]), (0.1, 'Yuh only see three.', [20.554, 20.727, 21.087, 21.407]), (0.2, 'Di tyre nah move.', [21.975, 22.127, 22.407, 22.727]), (0.1, 'Yuh pull it.', [23.367, 23.607, 23.927]), (0.1, 'Yuh bite it.', [24.167, 24.567, 24.807]), (0.1, 'Yuh put yuh foot pon it.', [25.127, 25.287, 25.42, 25.607, 25.927, 26.087]), (0.15, 'Di spoon fly off and lick yuh inna yuh forehead!', [26.479, 26.8, 27.047, 27.367, 27.527, 27.767, 27.927, 28.047, 28.207, 28.527]), (0.25, 'Yuh girl say, "Is dat mi good spoon?"', [29.194, 29.287, 29.607, 30.007, 30.167, 30.407, 30.607, 30.807]), (0.25, 'One hour.', [31.527, 31.767]), (0.2, 'Two hours.', [32.567, 32.727]), (0.1, 'Yuh have grease inna yuh ears.', [33.407, 33.527, 33.847, 34.127, 34.327, 34.807]), (0.2, 'Three hours.', [35.207, 35.527]), (0.2, 'It go back on.', [36.317, 36.407, 36.567, 36.807]), (0.15, 'Yuh pump it up.', [37.287, 37.487, 37.767, 37.927]), (0.25, 'It hold.', [38.327, 38.767]), (0.25, 'Yuh bawl out, "Mi a fuckin\' mechanic!"', [39.2, 39.407, 39.767, 40.127, 40.247, 40.567, 40.967]), (0.2, 'Yuh kiss di tyre.', [41.754, 42.007, 42.327, 42.527]), (0.1, 'Yuh tell di whole street.', [42.967, 43.127, 43.287, 43.527, 43.847]), (0.1, 'Yuh sit down pon di bike.', [44.601, 44.727, 44.887, 45.127, 45.247, 45.367]), (0.35, 'Pssss.', [46.14]), (0.3, 'Yuh push it back to di shop.', [46.921, 47.047, 47.207, 47.447, 47.607, 47.687, 47.847]), (0.1, 'Di man see yuh a come.', [48.487, 48.687, 48.887, 49.047, 49.207, 49.407]), (0.15, 'Him already have di card machine out.', [49.836, 50.127, 50.407, 50.567, 50.767, 51.047, 51.287]), (0.2, 'Him say, "Hundred and sixty."', [51.836, 52.007, 52.487, 52.847, 53.047]), (0.2, 'Yuh say, "Hundred and sixty?!', [53.76, 53.927, 54.247, 54.687, 54.967]), (0.1, 'Fi one bludclaat puncture?!"', [55.607, 55.847, 56.167, 56.727]), (0.25, 'Him say, "Two."', [57.516, 57.687, 58.167]), (0.2, 'Him point pon di back wheel.', [58.86, 59.087, 59.287, 59.407, 59.527, 59.767]), (0.2, '"Dis one did flat."', [60.3, 60.487, 60.647, 61.007]), (0.3, 'Him point pon di front.', [61.511, 61.687, 62.007, 62.167, 62.327]), (0.3, '"Dis one yuh fix."', [63.161, 63.287, 63.5, 63.807])]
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
