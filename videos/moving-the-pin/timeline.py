"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.04; END_LAST=59.6; TOTAL=63.0; SR=44100
Q=[(0.3, 'Chest press.', [0.161, 0.481]), (0.3, 'Last set.', [1.201, 1.601]), (0.35, 'Thirty-five kilos.', [2.161, 2.721]), (0.45, 'And it nearly fucking killed you.', [3.601, 3.761, 3.921, 4.401, 4.881, 5.281]), (0.35, 'You have a look round.', [6.068, 6.161, 6.281, 6.401, 6.561]), (0.4, "Nobody's watching.", [7.361, 7.761]), (0.35, 'So you move the pin down.', [8.641, 8.801, 8.961, 9.201, 9.401, 9.601]), (0.35, 'Just a bit.', [10.321, 10.481, 10.561]), (0.3, 'Fuck it, all the way down.', [11.281, 11.521, 11.841, 11.961, 12.081, 12.241]), (0.35, 'Hundred and twenty.', [12.801, 13.041, 13.201]), (0.4, "And you walk off like it's fuck all.", [13.921, 14.081, 14.241, 14.481, 14.721, 14.881, 15.201, 15.441]), (0.3, 'Then you hear it.', [16.294, 16.401, 16.601, 16.841]), (0.35, 'Fucking hell, mate, was that you?', [17.441, 17.921, 18.161, 18.401, 18.561, 18.801]), (0.3, 'Say no.', [19.601, 19.841]), (0.35, 'Just say no.', [20.481, 20.961, 21.201]), (0.4, 'Yeah, light day.', [22.108, 22.36, 22.721]), (0.25, 'Light fucking day?', [23.3, 23.75, 24.321]), (0.4, "What's wrong with you?", [24.881, 25.241, 25.441, 25.601]), (0.25, "Now he's telling people.", [26.241, 26.401, 26.641, 26.961]), (0.35, "He's telling fucking everyone.", [27.521, 27.681, 28.081, 28.401]), (0.3, 'Lads are nodding at you.', [29.281, 29.601, 29.761, 30.081, 30.241]), (0.3, 'Someone wants a photo.', [30.801, 30.961, 31.201, 31.641]), (0.45, "Someone's named their fucking baby after you.", [32.081, 32.401, 32.681, 32.841, 33.281, 33.761, 34.241]), (0.35, "By Friday, you're entered in a competition.", [34.561, 34.801, 35.414, 35.601, 35.841, 35.921, 36.521]), (0.4, "Britain's Strongest Man.", [37.254, 37.601, 38.161]), (0.45, 'You weigh eleven fucking stone.', [39.014, 39.161, 39.361, 40.001, 40.481]), (0.25, "There's a crowd.", [41.348, 41.521, 41.601]), (0.3, "There's cameras.", [42.294, 42.561]), (0.4, "Your mum's made a fucking banner.", [43.388, 43.481, 43.801, 43.921, 44.121, 44.561]), (0.3, "And there's the machine.", [45.281, 45.441, 45.641, 46.121]), (0.4, 'Hundred and twenty.', [46.641, 46.961, 47.441]), (0.35, "The champion's up first.", [47.921, 48.041, 48.561, 48.721]), (0.4, "He's fucking enormous.", [49.414, 49.801, 50.241]), (0.5, 'The lights go out for a second.', [51.201, 51.401, 51.601, 51.761, 51.921, 52.041, 52.161]), (0.35, "They come back on, and he's finished.", [52.828, 52.961, 53.121, 53.281, 53.761, 53.881, 54.161]), (0.35, 'Easy, he says.', [54.961, 55.761, 55.921]), (0.5, 'The crowd goes fucking mental.', [56.694, 56.801, 57.281, 57.721, 58.241]), (0.35, 'But you saw his hand.', [59.188, 59.281, 59.481, 59.681, 59.921]), (0.45, 'He moved the fucking pin.', [60.801, 61.041, 61.481, 61.641, 62.081]), (0.35, 'He looks at you.', [62.854, 62.961, 63.201, 63.361]), (0.45, 'You look at him.', [64.081, 64.241, 64.361, 64.481]), (0.5, 'Light day?', [65.201, 65.441]), (0.4, 'Yeah. Light fucking day.', [66.12, 67.05, 67.601, 68.001])]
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
for i,(b,e) in {15:(21.77,0),16:(23.27,0),42:(66.11,0)}.items():# quiet first or last sounds the loudness test misses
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
