"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.08; END_LAST=59.6; TOTAL=63.0; SR=44100
Q=[(0.3, 'Good session.', [0.12, 0.32]), (0.35, 'You just want your bag.', [1.2, 1.36, 1.52, 1.68, 1.84]), (0.4, 'You open the changing room door.', [2.64, 2.8, 3.04, 3.28, 3.52, 3.76]), (0.4, "Oh, for fuck's sake.", [4.48, 4.72, 5.12, 5.6]), (0.3, "There's an old man.", [6.547, 6.68, 6.8, 7.04]), (0.35, "He's completely fucking naked.", [7.76, 8.04, 8.8, 9.16]), (0.4, "And he's stood at your locker.", [9.973, 10.08, 10.32, 10.44, 10.56, 10.72]), (0.3, 'One foot up on the bench.', [11.653, 11.76, 12.0, 12.12, 12.24, 12.52]), (0.4, "Why's it always one fucking foot?", [13.2, 13.44, 13.6, 14.0, 14.32, 14.8]), (0.3, 'Eyes up.', [15.76, 16.0]), (0.4, 'Just keep your eyes up.', [16.96, 17.04, 17.28, 17.44, 17.68]), (0.45, 'Alright, son?', [18.394, 18.881]), (0.3, 'Fuck.', [19.761]), (0.4, 'He wants a chat.', [20.401, 20.534, 20.721, 20.881]), (0.3, "He asks what you're training.", [21.748, 21.841, 22.241, 22.361, 22.721]), (0.4, 'Chest, you say, to the ceiling.', [23.501, 24.241, 24.401, 24.841, 24.961, 25.121]), (0.35, "He's got a towel.", [25.881, 26.081, 26.201, 26.321]), (0.4, "It's round his fucking neck.", [27.11, 27.321, 27.521, 27.761, 28.241]), (0.3, 'He tells you about his knee.', [29.094, 29.161, 29.441, 29.601, 29.841, 30.081]), (0.35, 'He shows you his knee.', [30.841, 31.121, 31.361, 31.601, 31.841]), (0.45, "That's not all you fucking see.", [32.481, 32.801, 32.961, 33.121, 33.321, 33.761]), (0.35, 'Then he bends down for his sock.', [34.481, 34.801, 35.068, 35.401, 35.601, 35.801, 36.081]), (0.4, 'Time stops.', [37.201, 37.601]), (0.5, 'You see the entire fucking universe.', [38.641, 38.881, 39.121, 39.441, 40.161, 40.641]), (0.3, "Forty minutes, he's been talking.", [41.921, 42.321, 42.774, 42.961, 43.161]), (0.4, "He's not put on one fucking sock.", [43.881, 44.081, 44.321, 44.521, 44.721, 45.121, 45.601]), (0.35, 'Then he squints at you.', [46.401, 46.721, 46.961, 47.281, 47.441]), (0.4, "You're Dave's lad, aren't you?", [48.065, 48.361, 48.641, 48.881, 49.121]), (0.5, 'He knows your fucking dad.', [49.887, 50.001, 50.361, 50.561, 51.041]), (0.35, "Sunday dinner, there's a knock.", [51.921, 52.241, 52.841, 53.041, 53.121]), (0.35, "Guess who's fucking here.", [53.841, 54.121, 54.481, 54.881]), (0.35, 'Still no towel.', [55.681, 55.921, 56.161]), (0.45, 'Pass the gravy, son.', [56.873, 57.121, 57.241, 57.601]), (0.3, 'Years go by.', [58.321, 58.641, 58.801]), (0.3, 'You get old.', [59.681, 59.841, 60.001]), (0.4, 'Your knee starts to go.', [60.801, 60.921, 61.201, 61.561, 61.681]), (0.3, "One day, you're drying off.", [62.321, 62.561, 62.961, 63.121, 63.521]), (0.3, 'A young lad walks in.', [64.121, 64.241, 64.481, 64.721, 65.041]), (0.4, 'He just wants his bag.', [65.561, 65.681, 65.894, 66.081, 66.401]), (0.35, 'And your foot goes up on the bench.', [67.098, 67.241, 67.441, 67.761, 68.001, 68.121, 68.241, 68.521]), (0.45, 'All on its fucking own.', [69.321, 69.521, 69.601, 70.028, 70.321]), (0.4, 'Alright, son?', [71.037, 71.576])]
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
