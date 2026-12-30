"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.06; END_LAST=58.0; TOTAL=63.0; SR=44100
Q=[(0.2, "Your nan's doing forty on your fucking e-bike.", [0.231, 0.32, 0.76, 1.12, 1.52, 1.72, 1.88, 2.24]), (0.2, "She's eighty-one.", [3.12, 3.48]), (0.2, "She's got no helmet.", [4.48, 4.72, 4.96, 5.2]), (0.2, "And she's not fucking slowing down.", [6, 6.12, 6.48, 6.68, 7.04, 7.44]), (0.5, 'An hour ago, you stopped at the shop.', [8.533, 8.64, 8.96, 9.36, 9.6, 9.88, 10, 10.24]), (0.3, 'One kid walks over.', [10.88, 11.04, 11.28, 11.6]), (0.25, '"Can I have a go?"', [12.22, 12.4, 12.48, 12.6, 12.72]), (0.2, 'You say, "Just to the end of the road."', [13.493, 13.6, 14.16, 14.44, 14.56, 14.64, 14.76, 14.88, 15.12]), (0.35, "He's gone twenty fucking minutes.", [15.749, 16.04, 16.24, 16.88, 17.52]), (0.35, 'He comes back.', [18.24, 18.48, 18.8]), (0.2, "There's a queue.", [19.32, 19.48, 19.6]), (0.2, 'The postman has a go.', [20.36, 20.48, 20.96, 21.067, 21.12]), (0.2, 'The vicar has a go.', [21.72, 21.84, 22.24, 22.36, 22.48]), (0.2, 'The vicar does a fucking wheelie.', [23.177, 23.28, 23.6, 23.76, 23.92, 24.32]), (0.45, 'Then your nan puts her shopping down.', [25.2, 25.44, 25.6, 25.92, 26.16, 26.32, 26.8]), (0.2, '"Go on then."', [27.417, 27.52, 27.68]), (0.3, 'You say, "Nan, it\'s quite fast."', [28.4, 28.68, 29.2, 29.84, 30.16, 30.48]), (0.2, 'She says, "Good."', [31.36, 31.68, 32.16]), (0.35, "And she's fucking gone.", [32.84, 32.96, 33.28, 33.68]), (0.25, 'Past the school.', [34.686, 34.8, 34.88]), (0.2, 'Past the bingo.', [35.64, 35.8, 35.92]), (0.2, 'Past a fucking Audi.', [36.68, 36.88, 37.04, 37.52]), (0.45, 'Then you hear a siren.', [38.4, 38.72, 38.88, 39.04, 39.2]), (0.2, 'Thank fuck.', [40, 40.48]), (0.25, 'Police.', [41.48]), (0.4, 'He pulls her over.', [42.293, 42.4, 42.64, 42.8]), (0.2, 'He takes her off the bike.', [43.44, 43.64, 43.8, 43.92, 44.04, 44.16]), (0.35, 'He looks at it.', [44.944, 45.04, 45.28, 45.48]), (0.3, 'He looks at you.', [46.04, 46.16, 46.4, 46.56]), (0.35, '"Is this yours?"', [47.32, 47.44, 47.6]), (0.3, 'You say, "Yeah."', [48.537, 48.68, 49.28]), (0.4, 'He says, "Can I have a fucking go?"', [50.16, 50.32, 51.029, 51.28, 51.36, 51.52, 51.64, 52]), (0.7, 'That was Tuesday.', [52.857, 53, 53.2]), (0.3, "He's still got it.", [54.2, 54.56, 54.84, 55.04]), (0.45, "And your nan's got his fucking car.", [55.627, 55.76, 55.92, 56.28, 56.44, 56.64, 57.16])]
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
