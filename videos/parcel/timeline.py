"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.03; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, 'Yuh tell yuh girl di new part cost twenty pound.', [0.087, 0.247, 0.434, 0.567, 0.807, 0.967, 1.207, 1.527, 1.847, 2.327]), (0.2, 'It cost four hundred.', [3.18, 3.287, 3.687, 3.927]), (0.3, 'Ding dong.', [4.791, 5.047]), (0.2, 'She reach di door first.', [5.767, 6.047, 6.247, 6.447, 6.647]), (0.1, 'Di receipt tape pon di front of di box.', [7.354, 7.447, 7.847, 8.047, 8.167, 8.327, 8.567, 8.687, 8.807]), (0.2, 'Yuh run.', [9.434, 9.687]), (0.1, 'Yuh slide.', [10.22, 10.407]), (0.15, 'Yuh lick yuh toe pon di table!', [11.12, 11.287, 11.487, 11.687, 11.847, 11.967, 12.087]), (0.1, 'Yuh grab di box.', [12.711, 12.887, 13.127, 13.407]), (0.1, 'Yuh hug it like a baby.', [13.687, 13.927, 14.127, 14.247, 14.487, 14.567]), (0.25, 'She say, "Weh dat?"', [15.26, 15.367, 15.767, 15.927]), (0.2, 'Yuh say, "Socks."', [16.464, 16.567, 17.047]), (0.2, 'Di box weigh fifteen kilo.', [17.834, 17.927, 18.287, 18.567, 19.127]), (0.2, 'She say, "Heavy socks."', [19.9, 20.047, 20.407, 20.807]), (0.2, 'Yuh say, "Winter socks."', [21.527, 21.687, 22.087, 22.487]), (0.25, 'She see di receipt.', [23.255, 23.367, 23.487, 23.607]), (0.15, '"Four hundred pound?!"', [24.46, 24.727, 25.287]), (0.2, 'Yuh say, "Dat a di phone number."', [25.994, 26.087, 26.487, 26.687, 26.767, 26.887, 27.127]), (0.2, 'She say, "It have a pound sign."', [27.82, 27.927, 28.327, 28.567, 28.727, 28.847, 29.207]), (0.2, 'Yuh say, "...Is a English number."', [29.847, 30.007, 30.62, 30.887, 31.047, 31.447]), (0.25, 'She pick up her phone.', [32.3, 32.407, 32.567, 32.727, 32.887]), (0.1, 'She a call it.', [33.607, 33.767, 33.927, 34.247]), (0.2, 'Yuh start sweat.', [34.727, 34.887, 35.287]), (0.1, 'Yuh start pray.', [35.927, 36.087, 36.487]), (0.15, 'Somebody answer!', [37.207, 37.687]), (0.25, '"Hello, Dexter\'s Bikes!"', [38.687, 38.887, 39.367]), (0.1, '"Tell yuh man him fuckin\' motor ready too!"', [40, 40.167, 40.327, 40.527, 40.727, 41.047, 41.487, 41.687]), (0.3, 'She turn round slow.', [42.247, 42.487, 42.807, 43.207]), (0.2, '"Motor?"', [44.007]), (0.2, 'Yuh say, "Mi can explain."', [44.874, 44.967, 45.42, 45.607, 45.767]), (0.2, 'Yuh cyaan explain.', [46.601, 46.727, 47.047]), (0.25, 'Ding dong.', [47.916, 48.167]), (0.15, 'Another parcel.', [48.807, 49.287]), (0.15, 'Yuh say, "Dat one nah mine!"', [50.064, 50.167, 50.567, 50.727, 50.887, 51.127]), (0.15, 'She stop talk.', [51.815, 51.927, 52.247]), (0.1, 'She start sweat.', [52.887, 53.207, 53.527]), (0.15, 'Is fi her.', [54.167, 54.407, 54.727]), (0.1, 'One handbag.', [55.287, 55.527]), (0.2, 'Yuh say, "How much dat cost?"', [56.314, 56.607, 56.86, 56.967, 57.207, 57.367]), (0.25, 'She say, "...Twenty pound."', [58.14, 58.447, 58.887, 59.127]), (0.2, 'Yuh look pon di receipt.', [59.756, 59.927, 60.087, 60.207, 60.527]), (0.1, '"Nine hundred bludclaat pound?!"', [61.12, 61.447, 61.927, 62.647]), (0.3, 'She say, "Dat a di phone number."', [63.34, 63.447, 64.007, 64.167, 64.274, 64.407, 64.647])]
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
