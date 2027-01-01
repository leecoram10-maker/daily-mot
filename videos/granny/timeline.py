"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.07; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, 'Granny just challenge yuh to a race.', [0.087, 0.407, 0.727, 1.087, 1.207, 1.327, 1.447]), (0.12, 'She pon a mobility scooter.', [2.087, 2.247, 2.367, 2.487, 3.087]), (0.15, 'Yuh pon a e-bike weh do sixty.', [3.82, 3.927, 4.087, 4.327, 4.807, 4.887, 5.287]), (0.12, 'Yuh laugh.', [6.007, 6.247]), (0.25, 'She nuh laugh.', [7.1, 7.207, 7.367]), (0.3, 'She say, "If mi win,', [8.151, 8.247, 8.727, 8.967, 9.207]), (0.12, 'mi keep di bike."', [9.687, 9.927, 10.207, 10.327]), (0.25, 'Yuh say, "Granny, yuh have shopping inna yuh basket."', [11.114, 11.287, 11.687, 12.247, 12.407, 12.567, 12.927, 13.087, 13.287]), (0.25, 'She tek out di shopping.', [14.22, 14.407, 14.647, 14.807, 15.127]), (0.25, 'Now di whole street come outside.', [15.74, 15.807, 16.007, 16.407, 16.727, 16.887]), (0.12, 'Everybody a bet.', [17.607, 18.127, 18.247]), (0.25, 'And nobody a bet pon yuh.', [18.999, 19.287, 19.847, 20.007, 20.247, 20.487]), (0.3, 'Yuh say, "Weh unnu know weh mi nuh know?"', [21.114, 21.327, 21.687, 21.927, 22.167, 22.287, 22.447, 22.527, 22.767]), (0.3, 'Nobody answer.', [23.287, 23.767]), (0.3, 'Granny tek off her glasses.', [24.487, 24.807, 25.047, 25.287, 25.407]), (0.12, 'Granny tek out her teeth.', [26.167, 26.487, 26.647, 26.807, 27.047]), (0.12, 'She give dem to a man.', [27.607, 27.847, 28.007, 28.207, 28.327, 28.407]), (0.12, 'Di man have a headset.', [28.807, 28.967, 29.127, 29.247, 29.407]), (0.25, 'Yuh say, "Why she have a pit crew?"', [30.087, 30.247, 30.567, 30.807, 30.967, 31.087, 31.207, 31.527]), (0.25, 'Three.', [32.087]), (0.25, 'Two.', [33.127]), (0.25, 'One.', [34.087]), (0.25, 'Bomboclaat!', [35.007]), (0.12, 'Granny gone.', [35.82, 36.167]), (0.12, 'Di scooter a blow fire.', [36.727, 36.887, 37.247, 37.327, 37.687]), (0.2, 'Yuh a do sixty.', [38.234, 38.327, 38.407, 38.647]), (0.12, 'She pass yuh pon one wheel.', [39.287, 39.567, 39.727, 39.847, 40.167, 40.407]), (0.12, 'She a drink tea.', [40.887, 41.047, 41.127, 41.447]), (0.3, 'By di time yuh reach di finish line,', [42.074, 42.167, 42.367, 42.514, 42.647, 42.847, 42.967, 43.287]), (0.12, 'she done park up.', [43.767, 43.967, 44.167, 44.487]), (0.12, 'She a knit.', [44.887, 45.047, 45.207]), (0.25, 'She say, "Keys."', [45.895, 46.047, 46.407]), (0.25, 'Yuh say, "Granny, please."', [47.274, 47.447, 47.607, 48.167]), (0.3, 'She say, "Fuckin\' keys."', [48.967, 49.207, 49.66, 50.247]), (0.35, 'She open her garage.', [51.127, 51.447, 51.767, 51.927]), (0.3, 'Twelve e-bike in deh.', [52.807, 53.447, 53.927, 54.087]), (0.3, 'Den a next youth ride up pon a brand new one.', [54.547, 54.727, 54.807, 55.087, 55.287, 55.527, 55.647, 55.927, 56.14, 56.367, 56.567]), (0.25, 'Granny put back in her teeth.', [57.034, 57.407, 57.607, 57.767, 57.927, 58.087]), (0.2, 'She start shake.', [58.567, 58.807, 59.207]), (0.25, 'She say, "Young man...', [59.996, 60.087, 60.647, 61.167]), (0.12, 'yuh waan race?"', [61.5, 61.607, 61.927]), (0.3, 'Him laugh.', [62.647, 62.967]), (0.35, 'Yuh put fifty pound pon Granny.', [63.674, 63.767, 64.087, 64.407, 64.727, 64.967])]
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
