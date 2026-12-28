"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.08; END_LAST=59.0; TOTAL=63.0; SR=44100
Q=[(0.35, "You've just said yeah to a police officer.", [0.222, 0.32, 0.48, 0.88, 1.52, 1.64, 1.76, 2.16]), (0.4, "And you've got no idea what he asked.", [2.933, 3.04, 3.2, 3.52, 3.76, 4.2, 4.32, 4.48]), (0.3, "You didn't hear him.", [5.093, 5.16, 5.44, 5.6]), (0.45, 'So you laughed, and went, yeah.', [6.187, 6.28, 6.4, 6.773, 6.88, 8.0]), (0.3, 'Brilliant, he says.', [8.857, 9.653, 9.76]), (0.4, 'Get in.', [10.457, 10.56]), (0.4, "Now you're in a police station.", [11.28, 11.52, 11.68, 11.76, 11.92, 12.24]), (0.45, "Turns out, he'd asked if you saw who's nicking all the bikes.", [13.32, 13.52, 13.92, 14.16, 14.36, 14.48, 14.68, 14.92, 15.2, 15.52, 15.68, 15.8]), (0.35, 'You should tell him.', [16.64, 16.8, 16.96, 17.36]), (0.45, "But he's made you a tea.", [18.023, 18.12, 18.4, 18.56, 18.8, 19.28]), (0.35, 'So you make someone up.', [19.68, 20.0, 20.16, 20.32, 20.64]), (0.35, 'Tall.', [21.274]), (0.35, 'Beard.', [21.947]), (0.45, 'Massive nose.', [22.56, 22.96]), (0.35, "Ten minutes later, they've got him.", [23.897, 24.04, 24.24, 24.853, 25.04, 25.44]), (0.45, 'Lucky guess.', [25.84, 26.16]), (0.35, "Where's he keep the bikes?", [27.093, 27.24, 27.36, 27.52, 27.64]), (0.45, 'Er, the old car wash?', [28.467, 29.2, 29.36, 29.68, 29.92]), (0.4, 'Four hundred bikes.', [30.72, 31.2, 31.76]), (0.45, 'Another lucky guess.', [32.973, 33.08, 33.72]), (0.3, "Now you've got your own desk.", [34.352, 34.48, 34.72, 34.84, 34.96, 35.2]), (0.4, "You've got a mug with your name on it.", [35.893, 36.04, 36.32, 36.373, 36.64, 36.84, 37.08, 37.24, 37.36]), (0.3, 'Who drives the van, they ask.', [37.973, 38.04, 38.36, 38.48, 39.067, 39.2]), (0.35, 'Er, Gary?', [39.84, 40.96]), (0.45, "They've got Gary.", [41.347, 41.52, 41.76]), (0.35, "By Friday, they've arrested nineteen people.", [42.693, 43.0, 43.333, 43.52, 44.16, 45.16]), (0.35, 'They give you a medal.', [45.627, 45.76, 45.88, 46.08, 46.24]), (0.45, "Your mum's crying in the front row.", [46.88, 47.0, 47.44, 47.88, 48.0, 48.2, 48.64]), (0.35, 'Just the boss left, he says.', [49.185, 49.28, 49.48, 49.68, 50.24, 50.4]), (0.45, 'Nobody knows who he is.', [51.147, 51.44, 51.76, 51.88, 52.0]), (0.35, 'Funny, though.', [52.72, 53.12]), (0.5, 'How did you know about the car wash?', [53.8, 53.92, 54.16, 54.32, 54.48, 54.72, 54.88, 55.12]), (0.6, 'You go a bit quiet.', [55.92, 56.04, 56.16, 56.24, 56.48]), (0.4, 'Because you pay the rent on it.', [57.571, 57.68, 57.84, 58.0, 58.2, 58.4, 58.72]), (0.35, "They weren't guesses.", [59.04, 59.24, 59.56]), (0.45, "They're your bikes.", [60.293, 60.6, 60.76]), (0.45, "You've just grassed up your entire team.", [61.6, 61.88, 62.12, 62.4, 62.56, 62.84, 63.64]), (0.4, 'Then he leans in, and asks you one more thing.', [64.08, 64.48, 64.64, 65.04, 65.413, 65.52, 65.84, 66.08, 66.32, 66.64]), (0.4, "You don't quite hear him.", [67.28, 67.36, 67.6, 67.96, 68.32]), (0.4, 'So you laugh, and you go, yeah.', [68.64, 68.76, 68.88, 69.253, 69.36, 69.56, 70.773])]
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
