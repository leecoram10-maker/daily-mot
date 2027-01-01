"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.07; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, "Somebody jus' message yuh:", [0.311, 0.56, 0.8, 1.147]), (0.1, '"Is dis item still available?"', [1.52, 1.76, 2, 2.32, 2.72]), (0.15, 'Yuh put it up four seconds ago.', [3.394, 3.52, 3.64, 3.76, 4.12, 4.32, 4.72]), (0.15, 'Yuh say, "Yes."', [5.347, 5.52, 5.76]), (0.1, 'Him never reply again.', [6.571, 6.72, 7.16, 7.52]), (0.2, 'Him dead.', [7.92, 8.32]), (0.2, 'Next man say, "Wah yuh lowest price?"', [9, 9.12, 9.36, 9.68, 9.88, 10.16, 10.52]), (0.1, 'Yuh say, "Two grand."', [10.96, 11.12, 11.44, 11.68]), (0.1, 'Him say, "Fifty pound."', [12.32, 12.56, 12.88, 13.28]), (0.2, 'Yuh bludclaat mad?!', [13.833, 14.08, 14.8]), (0.25, 'Next man waan swap it.', [15.44, 15.68, 15.88, 16.16, 16.48]), (0.15, 'Fi a lizard.', [16.88, 17.04, 17.2]), (0.1, 'Him send a picture.', [17.84, 18.08, 18.24, 18.52]), (0.15, 'Di lizard look depressed.', [19.024, 19.12, 19.52, 19.8]), (0.2, 'Next woman say, "Can yuh deliver?"', [20.72, 20.96, 21.28, 21.6, 21.84, 22.12]), (0.1, 'She live inna Spain.', [22.64, 22.8, 22.92, 23.2]), (0.2, 'Next man say, "Mi outside."', [24.08, 24.4, 24.72, 25.36, 25.76]), (0.1, 'Yuh never give him yuh address.', [26.947, 27.2, 27.52, 27.68, 27.787, 27.92]), (0.2, 'Yuh look outside.', [28.713, 28.8, 29.04]), (0.2, 'Him wave.', [29.92, 30.16]), (0.2, 'Him kick di tyre.', [30.971, 31.12, 31.28, 31.44]), (0.1, 'Him suck him teeth.', [31.973, 32.24, 32.52, 32.72]), (0.1, 'Him say, "It have a scratch."', [33.267, 33.44, 33.76, 34, 34.16, 34.32]), (0.1, 'Yuh say, "Dat a di logo."', [35.04, 35.2, 35.493, 35.68, 35.76, 36]), (0.2, 'Him sit down pon it.', [36.72, 36.96, 37.12, 37.36, 37.52]), (0.1, 'Him mek di noise wid him mouth.', [37.92, 38.08, 38.24, 38.4, 38.68, 38.8, 38.96]), (0.15, '"Vroom."', [39.584]), (0.2, 'Him ring him wife.', [40.629, 40.8, 41.04, 41.2]), (0.1, 'Him ring him cousin.', [41.72, 41.92, 42.08, 42.24]), (0.1, 'Di cousin say, "Offer him fifty."', [42.84, 42.96, 43.28, 43.68, 43.92, 44.12]), (0.25, 'Him ride it fi one hour.', [44.844, 44.96, 45.2, 45.36, 45.6, 45.92]), (0.1, 'Him come back wid shopping.', [46.453, 46.64, 46.88, 47, 47.2]), (0.2, 'Him say, "It perfect.', [47.9, 48.08, 48.4, 48.64]), (0.1, 'Mi love it.', [49.48, 49.68, 49.92]), (0.1, 'Mi tek it."', [50.28, 50.4, 50.76]), (0.2, 'Yuh nearly cry.', [51.193, 51.36, 51.76]), (0.1, 'Yuh say, "Two grand."', [52.52, 52.72, 53.08, 53.44]), (0.25, 'Him count out di money.', [54.152, 54.4, 54.8, 54.92, 55.04]), (0.2, 'Slow.', [55.84]), (0.2, 'Ten.', [56.84]), (0.2, 'Twenty.', [57.6]), (0.2, 'Thirty.', [58.4]), (0.2, 'Forty.', [59.12]), (0.35, 'Fifty.', [59.827]), (0.3, 'Yuh say, "Get off mi fuckin\' drive."', [60.551, 60.72, 61.093, 61.28, 61.52, 61.84, 62.24]), (0.3, 'Him walk to di gate.', [62.947, 63.12, 63.44, 63.56, 63.68]), (0.2, 'Him stop.', [64.427, 64.64]), (0.2, 'Him tek out him phone.', [65.387, 65.52, 65.76, 66, 66.16]), (0.25, 'Yuh phone buzz.', [66.869, 67.04, 67.36]), (0.25, '"Is dis item still available?"', [68.137, 68.24, 68.48, 68.8, 69.04])]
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
for i,(b,e) in {42:(None,59.48),43:(59.72,60.30),44:(60.50,None),46:(None,65.14),47:(65.32,None)}.items():# quiet first or last sounds the loudness test misses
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
